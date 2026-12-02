"""Shared fixtures for the parity checks: an API client for the target app and the results file."""

import json
import os
import re
import time
import subprocess
import uuid

import httpx
import pytest

pytest_plugins = ["ui"]

BASE_URL = os.environ.get("LINKDING_URL", "http://127.0.0.1:8000").rstrip("/")
TOKEN = os.environ.get("LINKDING_TOKEN", "")
TOKEN_OTHER = os.environ.get("LINKDING_TOKEN_OTHER", "")
TOKEN_JOBS = os.environ.get("LINKDING_TOKEN_JOBS", "")
TOKEN_SHARING = os.environ.get("LINKDING_TOKEN_SHARING", "")
TOKEN_SETTINGS = os.environ.get("LINKDING_TOKEN_SETTINGS", "")
# "original" or "port": which of the two is being checked.
TARGET = os.environ.get("PARITY_TARGET", "original")
RESULTS_PATH = os.environ.get("PARITY_RESULTS", "")
FIXTURE = os.environ.get("FIXTURE_URL", "http://127.0.0.1:9100").rstrip("/")
# Skips the network fetch and the web archive lookup, so checks do not depend on the internet.
QUIET = {"disable_scraping": "", "disable_html_snapshot": ""}


def expected_gap(gap_id):
    """Marks a check that cannot pass on the port yet; it still runs and must fail."""
    return pytest.mark.xfail(reason=gap_id, strict=True)  # gaps-ok


def api_client(token):
    """A client for /api/ that signs its requests with `token`."""
    return httpx.Client(base_url=f"{BASE_URL}/api", headers={"Authorization": f"Token {token}"}, timeout=20)


@pytest.fixture(scope="session")
def api():
    with api_client(TOKEN) as client:
        yield client


@pytest.fixture(scope="session")
def other_api():
    """A client for a second account, which must never see the first account's data."""
    if not TOKEN_OTHER:
        pytest.fail("LINKDING_TOKEN_OTHER is not set: the target needs a second account")
    with api_client(TOKEN_OTHER) as client:
        yield client


def wipe_account(client):
    """Deletes every bookmark (live and archived) and every tag of the client's account."""
    for path in ("/bookmarks/?limit=1000", "/bookmarks/archived/?limit=1000"):
        for bookmark in client.get(path).json()["results"]:
            client.delete(f"/bookmarks/{bookmark['id']}/")
    for tag in client.get("/tags/?limit=1000").json()["results"]:
        client.delete(f"/tags/{tag['id']}/")


@pytest.fixture(scope="session")
def jobs_api():
    """A client for the account whose profile has favicons and snapshots on; the background-job checks use it alone."""
    if not TOKEN_JOBS:
        pytest.fail("LINKDING_TOKEN_JOBS is not set: the target needs an account with favicons and snapshots on")
    with api_client(TOKEN_JOBS) as client:
        yield client
        wipe_account(client)


@pytest.fixture(scope="session")
def sharing_api():
    """A client for the account whose profile has sharing on; the checks of the shared marks use it alone."""
    if not TOKEN_SHARING:
        pytest.fail("LINKDING_TOKEN_SHARING is not set: the target needs an account with sharing on")
    with api_client(TOKEN_SHARING) as client:
        yield client
        wipe_account(client)


@pytest.fixture(scope="session")
def settings_api():
    """A client for the account the settings page checks change and put back; no other check uses it."""
    if not TOKEN_SETTINGS:
        pytest.fail("LINKDING_TOKEN_SETTINGS is not set: the target needs an account for the settings checks")
    with api_client(TOKEN_SETTINGS) as client:
        yield client
        wipe_account(client)


def eventually(read, seconds=40):
    """Polls `read()` until it gives something other than None or False, and returns that; the jobs run on their own time."""
    deadline = time.time() + seconds
    while time.time() < deadline:
        found = read()
        if found:
            return found
        time.sleep(0.5)
    return read()


def port_auth(action, username, **given):
    """The reply of the port's auth plugin to one action asked in the name of a parity account."""
    return httpx.post(f"{BASE_URL}/__jac/auth/{action}", json={"username": username, "password": "parity-pass", **given}, timeout=20)


# WORKAROUND(GAP-059): the port's command line cannot be reached with an API token.
def port_session(username):
    """The token of a signed-in session of the port, which its pages and command line act with (an API token opens /api/ only)."""
    response = port_auth("login", username)
    assert response.status_code == 200, response.text
    return response.json()["data"]["token"]


def post_form(client, path, data, page="/settings/general", **options):
    """Posts a form of the original with the CSRF token that `page` carries."""
    token = WebNetscape.csrf(client.get(page).text)
    return client.post(path, data={"csrfmiddlewaretoken": token, **data}, **options)


def finished_asset(client, bookmark_id):
    """The bookmark's first asset once its job is over, or None if it is still pending after the wait."""

    def read():
        response = client.get(f"/bookmarks/{bookmark_id}/assets/")
        assert response.status_code == 200, response.text
        body = response.json()
        found = body["results"] if isinstance(body, dict) else body
        return found[0] if found and found[0]["status"] != "pending" else None

    return eventually(read)


class WebNetscape:
    """The original's import form and export view, used through a signed-in browser session."""

    def __init__(self, username="parity"):
        self.http = httpx.Client(base_url=BASE_URL, follow_redirects=False, timeout=60)
        page = self.http.get("/login/")
        form = {"username": username, "password": "parity-pass", "csrfmiddlewaretoken": self.csrf(page.text)}
        assert self.http.post("/login/", data=form).status_code == 302

    @staticmethod
    def csrf(page):
        marker = 'name="csrfmiddlewaretoken" value="'
        start = page.index(marker) + len(marker)
        return page[start : page.index('"', start)]

    def import_text(self, text, map_private_flag=False):
        data = {"map_private_flag": "on"} if map_private_flag else {}
        files = {"import_file": ("bookmarks.html", text.encode("utf-8"), "text/html")}
        assert post_form(self.http, "/settings/import", data, files=files).status_code == 302

    def export_text(self):
        response = self.http.get("/settings/export")
        assert response.status_code == 200
        return response.text


class CliNetscape:
    """The port's command-line app, which acts with a signed-in session of a parity user."""

    def __init__(self, program, tmp_path, username="parity"):
        self.program = program
        self.tmp_path = tmp_path
        self.env = {**os.environ, "JAC_REMOTE_API": BASE_URL, "JAC_REMOTE_TOKEN": port_session(username)}

    def run(self, *args):
        done = subprocess.run([self.program, *args], env=self.env, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stdout + done.stderr
        return done.stdout

    def import_text(self, text, map_private_flag=False):
        path = self.tmp_path / "import.html"
        path.write_text(text, encoding="utf-8")
        self.run("import", str(path), *(["--map-private-flag"] if map_private_flag else []))

    def export_text(self):
        path = self.tmp_path / "export.html"
        self.run("export", str(path))
        return path.read_bytes().decode("utf-8")


def netscape_of(username, tmp_path):
    """Imports and exports Netscape files for one parity account: the original's web form, or the port's CLI (PARITY_CLI)."""
    program = os.environ.get("PARITY_CLI", "")
    if program:
        yield CliNetscape(program, tmp_path, username)
    else:
        driver = WebNetscape(username)
        yield driver
        driver.http.close()


@pytest.fixture
def netscape(tmp_path):
    yield from netscape_of("parity", tmp_path)


@pytest.fixture
def netscape_jobs(tmp_path):
    """The same import and export, for the account whose profile wants favicons and snapshots."""
    yield from netscape_of("parity3", tmp_path)


class Made:
    """A token a check made: its key, and what removes it."""

    def __init__(self, key, handle):
        self.key = key
        self.handle = handle


class WebTokens:
    """The original's API tokens, made and removed on its integrations page by the signed-in user."""

    def __init__(self):
        self.web = WebNetscape()

    def page(self):
        return self.web.http.get("/settings/integrations")

    def create(self, name):
        made = post_form(self.web.http, "/settings/integrations/create-api-token", {"name": name}, "/settings/integrations")
        assert made.status_code == 302, made.text
        page = self.page().text
        key = re.search(r'value="([0-9a-f]{40})"\s[^>]*id="new-token-key"', page).group(1)
        # The newest token is listed first.
        ident = re.search(r'name="token_id"\s+value="(\d+)"', page).group(1)
        return Made(key, ident)

    def delete(self, made):
        post_form(self.web.http, "/settings/integrations/delete-api-token", {"token_id": made.handle}, "/settings/integrations")


class PortTokens:
    """The port's API tokens, made and removed through its auth plugin with the user's name and password."""

    def create(self, name):
        response = port_auth("create_token", "parity", name=name)
        assert response.status_code == 200, response.text
        key = response.json()["data"]["token"]
        return Made(key, key)

    def delete(self, made):
        port_auth("delete_token", "parity", key=made.handle)


@pytest.fixture(scope="session")
def tokens():
    """Makes and removes API tokens of the parity user the way the target lets a user do it."""
    return PortTokens() if TARGET == "port" else WebTokens()


@pytest.fixture(scope="session")
def anonymous():
    with httpx.Client(base_url=f"{BASE_URL}/api", timeout=20) as client:
        yield client


@pytest.fixture
def unique():
    """A short token that makes urls and tag names unique to one check."""
    return uuid.uuid4().hex[:10]


@pytest.fixture
def make_bookmark(api, unique):
    """Creates bookmarks through the API and deletes them when the check ends."""
    created = []

    def make(**fields):
        body = {"url": f"https://example.com/{unique}/{len(created)}", **fields}
        response = api.post("/bookmarks/", params=QUIET, json=body)
        assert response.status_code == 201, response.text
        created.append(response.json()["id"])
        return response.json()

    yield make
    for bookmark_id in created:
        api.delete(f"/bookmarks/{bookmark_id}/")


@pytest.fixture
def make_tag(api, unique):
    """Creates tags through the API and deletes them when the check ends."""
    created = []

    def make(suffix="t"):
        response = api.post("/tags/", json={"name": f"{unique}-{suffix}"})
        assert response.status_code == 201, response.text
        created.append(response.json()["id"])
        return response.json()

    yield make
    for tag_id in created:
        api.delete(f"/tags/{tag_id}/")


def pytest_sessionfinish(session, exitstatus):
    if not RESULTS_PATH:
        return
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    stats = reporter.stats if reporter else {}
    passed = len(stats.get("passed", []))
    total = sum(len(stats.get(kind, [])) for kind in ("passed", "failed", "error", "skipped", "xfailed", "xpassed"))  # gaps-ok
    with open(RESULTS_PATH, "w") as out:
        json.dump({"passed": passed, "total": total}, out)
        out.write("\n")
