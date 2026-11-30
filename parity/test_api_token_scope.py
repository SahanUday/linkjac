"""An API token opens the REST API and nothing else: the pages, and what the pages do, want a signed-in session."""

import os
from html.parser import HTMLParser

import httpx
import pytest

from conftest import BASE_URL, QUIET, TOKEN, TOKEN_JOBS, WebNetscape, port_session

# The last header is one the port's transport uses between itself and its sign-in; a client's own word for it must count for nothing.
CREDENTIALS = [("Token", {}), ("Bearer", {}), ("Token", {"X-Linkjac-Api": "yes"}), ("Bearer", {"X-Linkjac-Api": "yes"})]
IDS = ["token", "bearer", "token-claiming-the-api", "bearer-claiming-the-api"]


def with_token(keyword, extra, key):
    return httpx.Client(base_url=BASE_URL, headers={"Authorization": f"{keyword} {key}", **extra}, follow_redirects=False, timeout=30)


class FormFields(HTMLParser):
    """The names and values a browser would send for the form that holds the button `button`."""

    def __init__(self, button):
        super().__init__()
        self.button, self.forms, self.open, self.select, self.area = button, [], None, None, None

    def handle_starttag(self, tag, attrs):
        got = dict(attrs)
        name = got.get("name")
        if tag == "form":
            self.open = {"fields": {}, "buttons": []}
            self.forms.append(self.open)
        elif self.open is None:
            return
        elif tag in ("input", "button") and got.get("type") in ("submit", "button"):
            self.open["buttons"].append(name)
        elif tag == "input" and name and (got.get("type") not in ("checkbox", "radio") or "checked" in got):
            self.open["fields"][name] = got.get("value") or ("on" if got.get("type") == "checkbox" else "")
        elif tag == "select" and name:
            self.select = name
        elif tag == "option" and self.select and (self.select not in self.open["fields"] or "selected" in got):
            self.open["fields"][self.select] = got.get("value") or ""
        elif tag == "textarea" and name:
            self.area = name
            self.open["fields"][name] = ""

    def handle_data(self, data):
        if self.area:
            self.open["fields"][self.area] += data

    def handle_endtag(self, tag):
        if tag == "form":
            self.open = None
        elif tag == "select":
            self.select = None
        elif tag == "textarea":
            self.area = None

    def fields(self):
        return next(form["fields"] for form in self.forms if self.button in form["buttons"])


class WebPages:
    """The original's views. A form carries a CSRF token the caller could have, so a refusal is about who is asking."""

    def __init__(self, username):
        self.session = WebNetscape(username).http

    @staticmethod
    def served(response):
        if response.status_code == 302 and "/login" in response.headers["location"]:
            return False
        assert response.status_code != 401, response.text
        assert response.status_code in (200, 302), f"{response.status_code} {response.text[:200]}"
        return True

    @staticmethod
    def send(client, path, data):
        token = WebNetscape.csrf(client.get("/login/", headers={"Authorization": ""}).text) if "Authorization" in client.headers else None
        token = token or WebNetscape.csrf(client.get("/settings/general").text)
        return client.post(path, data={"csrfmiddlewaretoken": token, **data})

    def export(self, client):
        response = client.get("/settings/export")
        return response.text if self.served(response) else None

    def listing(self, client, query):
        response = client.get("/bookmarks", params={"q": query})
        return response.text if self.served(response) else None

    def add(self, client, url):
        return self.served(self.send(client, "/bookmarks/new", {"url": url, "tag_string": ""}))

    def remove(self, client, ident):
        return self.served(self.send(client, "/bookmarks/action", {"remove": str(ident)}))

    def set_favicons(self, client, wanted):
        form = FormFields("update_profile")
        form.feed(self.session.get("/settings/general").text)
        data = {**form.fields(), "update_profile": ""}
        data.pop("csrfmiddlewaretoken", None)
        data.pop("enable_favicons", None)
        if wanted:
            data["enable_favicons"] = "on"
        return self.served(self.send(client, "/settings/update", data))


class PortPages:
    """The calls the port's pages and command line make."""

    def __init__(self, username):
        self.session = httpx.Client(base_url=BASE_URL, headers={"Authorization": f"Bearer {port_session(username)}"}, timeout=30)

    @staticmethod
    def call(client, endpoint, **args):
        response = client.post(f"/__jac/call/api/{endpoint}", json={"args": args})
        if response.status_code == 401:
            return False, None
        assert response.status_code == 200, f"{response.status_code} {response.text[:200]}"
        return True, response.json()["data"]

    def export(self, client):
        return self.call(client, "admin/export_bookmarks")[1]

    def listing(self, client, query):
        found = self.call(client, "web_list/bookmark_page", q=query, page=1)[1]
        return None if found is None else " ".join(item["url"] for item in found["items"])

    def add(self, client, url):
        return self.call(client, "web_form/save_bookmark", bookmark_id=0, url=url, title="", description="", notes="", tag_string="", unread=False)[0]

    def remove(self, client, ident):
        return self.call(client, "web_actions/remove_bookmark", bookmark_id=ident)[0]

    def set_favicons(self, client, wanted):
        return self.call(client, "web_settings/change_profile", enable_favicons=wanted, enable_automatic_html_snapshots=True)[0]


def pages_of(username):
    return PortPages(username) if os.environ.get("PARITY_TARGET") == "port" else WebPages(username)


@pytest.fixture(scope="module")
def pages():
    return pages_of("parity")


@pytest.mark.parametrize("keyword,extra", CREDENTIALS, ids=IDS)
def test_an_api_token_reads_no_page(pages, make_bookmark, keyword, extra):
    url = make_bookmark()["url"]
    assert url in pages.export(pages.session)
    assert url in pages.listing(pages.session, url)
    with with_token(keyword, extra, TOKEN) as client:
        assert pages.export(client) is None
        assert pages.listing(client, url) is None


@pytest.mark.parametrize("keyword,extra", CREDENTIALS, ids=IDS)
def test_an_api_token_adds_and_removes_nothing(pages, api, make_bookmark, unique, keyword, extra):
    kept = make_bookmark()
    url = f"https://scope.example/{unique}"
    with with_token(keyword, extra, TOKEN) as client:
        assert not pages.add(client, url)
        assert not pages.remove(client, kept["id"])
    assert api.get("/bookmarks/", params={"q": url, **QUIET}).json()["count"] == 0
    assert api.get(f"/bookmarks/{kept['id']}/").status_code == 200
    # The same two actions, from a signed-in session, do what they say.
    assert pages.add(pages.session, url)
    added = api.get("/bookmarks/", params={"q": url}).json()["results"]
    assert [b["url"] for b in added] == [url]
    assert pages.remove(pages.session, added[0]["id"])
    assert api.get(f"/bookmarks/{added[0]['id']}/").status_code == 404


@pytest.mark.parametrize("keyword,extra", CREDENTIALS, ids=IDS)
def test_an_api_token_changes_no_setting(jobs_api, keyword, extra):
    owner = pages_of("parity3")
    wanted = lambda: jobs_api.get("/user/profile/").json()["enable_favicons"]
    assert wanted() is True
    try:
        with with_token(keyword, extra, TOKEN_JOBS) as client:
            assert not owner.set_favicons(client, False)
        assert wanted() is True
        assert owner.set_favicons(owner.session, False)
        assert wanted() is False
    finally:
        owner.set_favicons(owner.session, True)
    assert wanted() is True
