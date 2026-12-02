"""Favicons: a bookmark of an account that wants them gets its site's icon some time after it is made, from the provider the app is pointed at."""

import time

import httpx
import pytest

from conftest import BASE_URL, FIXTURE, QUIET, eventually

PNG_FILE = "http_127_0_0_1.png"


def make(client, url, **fields):
    response = client.post("/bookmarks/", params=QUIET, json={"url": url, **fields})
    assert response.status_code == 201, response.text
    return response.json()


def favicon_of(client, bookmark_id):
    return lambda: client.get(f"/bookmarks/{bookmark_id}/").json()["favicon_url"]


def test_a_bookmark_gets_the_favicon_of_its_site(jobs_api, unique):
    made = make(jobs_api, f"{FIXTURE}/page?{unique}")
    address = eventually(favicon_of(jobs_api, made["id"]))
    assert address == f"{BASE_URL}/static/{PNG_FILE}"
    icon = httpx.get(address)
    assert icon.status_code == 200 and icon.headers["content-type"] == "image/png"
    assert icon.content == httpx.get(f"{FIXTURE}/favicon/127.0.0.1").content


def test_another_bookmark_of_the_same_site_shares_the_file(jobs_api, unique):
    first = make(jobs_api, f"{FIXTURE}/page?{unique}a")
    second = make(jobs_api, f"{FIXTURE}/no-title?{unique}b")
    assert eventually(favicon_of(jobs_api, first["id"])) == eventually(favicon_of(jobs_api, second["id"]))


def test_an_account_that_does_not_want_favicons_gets_none(api, jobs_api, unique):
    unwanted = make(api, f"{FIXTURE}/page?{unique}u")
    wanted = make(jobs_api, f"{FIXTURE}/page?{unique}w")
    assert eventually(favicon_of(jobs_api, wanted["id"]))
    assert api.get(f"/bookmarks/{unwanted['id']}/").json()["favicon_url"] is None
    api.delete(f"/bookmarks/{unwanted['id']}/")


def test_a_favicon_that_is_not_there_is_not_served():
    assert httpx.get(f"{BASE_URL}/static/no_such_favicon.png").status_code == 404


def test_a_site_whose_icon_is_not_the_image_it_says_does_not_hold_up_the_others(jobs_api, unique):
    make(jobs_api, f"http://liar.test/{unique}")
    good = make(jobs_api, f"{FIXTURE}/page?{unique}")
    assert eventually(favicon_of(jobs_api, good["id"])) == f"{BASE_URL}/static/{PNG_FILE}"
    time.sleep(6)  # long enough for the port's work to come round three times, if it asked for the liar's icon again each time
    asked = [path for path in httpx.get(f"{FIXTURE}/__seen").json() if path == "/favicon/liar.test"]
    assert len(asked) <= 2


OTHER_TYPES = [
    ("ico.test", "http_ico_test.ico", "image/x-icon"),
    ("jpeg.test", "http_jpeg_test.jpg", "image/jpeg"),
    ("svg.test", "http_svg_test.svg", "image/svg+xml"),
]


@pytest.mark.parametrize("host,file,kind", OTHER_TYPES)
def test_an_icon_that_is_not_a_png_is_kept_under_its_own_extension(jobs_api, unique, host, file, kind):
    made = make(jobs_api, f"http://{host}/{unique}")
    address = eventually(favicon_of(jobs_api, made["id"]))
    assert address == f"{BASE_URL}/static/{file}"
    icon = httpx.get(address)
    assert icon.status_code == 200 and icon.headers["content-type"].split(";")[0] == kind
    assert icon.content == httpx.get(f"{FIXTURE}/favicon/{host}").content


def test_an_icon_whose_type_has_a_parameter_is_kept_under_a_name_that_ends_in_none(jobs_api, unique):
    made = make(jobs_api, f"http://typed.test/{unique}")
    address = eventually(favicon_of(jobs_api, made["id"]))
    assert address == f"{BASE_URL}/static/http_typed_testNone"
    icon = httpx.get(address)
    assert icon.status_code == 200 and icon.headers["content-type"] == "application/octet-stream"
    assert icon.content == httpx.get(f"{FIXTURE}/favicon/typed.test").content
