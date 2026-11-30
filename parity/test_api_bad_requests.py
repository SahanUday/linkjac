"""Requests a client gets wrong: bodies that are not text or not JSON, no body, and a Content-Length that is no number. Each is answered, none cuts the connection."""

import http.client
from urllib.parse import urlsplit

import pytest

from conftest import BASE_URL, QUIET, TOKEN

NOT_TEXT = b'{"url": "https://example.com/\xff\xfe", "name": "\xff"}'
PARSE_ERROR = "JSON parse error - "
JSON_BODY = {"Content-Type": "application/json"}


def raw(method, path, headers, body=b""):
    """One request with exactly these headers, so a wrong Content-Length reaches the server as written."""
    where = urlsplit(BASE_URL)
    link = http.client.HTTPConnection(where.hostname, where.port, timeout=20)
    try:
        link.putrequest(method, f"/api{path}")
        for name, value in headers.items():
            link.putheader(name, value)
        link.endheaders(body or None)
        got = link.getresponse()
        return got.status, got.read()
    finally:
        link.close()


def assert_parse_error(response):
    assert response.status_code == 400, response.text
    assert list(response.json()) == ["detail"], response.text
    assert response.json()["detail"].startswith(PARSE_ERROR), response.text


def tag_count(api):
    return api.get("/tags/").json()["count"]


@pytest.mark.parametrize("body", [NOT_TEXT, b'{"name":', b"  "], ids=["not-utf8", "cut-short", "spaces"])
def test_an_unreadable_body_is_a_parse_error_and_makes_nothing(api, make_bookmark, body):
    made = make_bookmark(title="kept")
    tags = tag_count(api)
    bookmarks = api.get("/bookmarks/").json()["count"]
    one = f"/bookmarks/{made['id']}/"
    assert_parse_error(api.post("/tags/", content=body, headers=JSON_BODY))
    assert_parse_error(api.post("/bookmarks/", params=QUIET, content=body, headers=JSON_BODY))
    assert_parse_error(api.put(one, content=body, headers=JSON_BODY))
    assert_parse_error(api.patch(one, content=body, headers=JSON_BODY))
    assert tag_count(api) == tags
    assert api.get("/bookmarks/").json()["count"] == bookmarks
    assert api.get(one).json()["title"] == "kept"


def test_a_body_that_is_not_text_is_ignored_where_no_body_is_read(api, anonymous, make_bookmark):
    made = make_bookmark()
    assert api.request("GET", "/tags/", content=NOT_TEXT, headers=JSON_BODY).status_code == 200
    assert api.put("/bookmarks/999999999/", content=NOT_TEXT, headers=JSON_BODY).status_code == 404
    assert api.post(f"/bookmarks/{made['id']}/archive/", content=NOT_TEXT, headers=JSON_BODY).status_code == 204
    refused = anonymous.post("/tags/", content=NOT_TEXT, headers=JSON_BODY)
    assert refused.status_code == 401, refused.text
    assert refused.json() == {"detail": "Authentication credentials were not provided."}


def test_no_body_reads_as_a_body_with_no_fields(api, make_bookmark):
    made = make_bookmark(title="kept")
    one = f"/bookmarks/{made['id']}/"
    required = ["This field is required."]
    assert api.post("/tags/", headers=JSON_BODY).json() == {"name": required}
    assert api.post("/bookmarks/", params=QUIET, headers=JSON_BODY).json() == {"url": required}
    assert api.put(one, headers=JSON_BODY).json() == {"url": required}
    patched = api.patch(one, headers=JSON_BODY)
    assert patched.status_code == 200, patched.text
    assert patched.json()["title"] == "kept"


@pytest.mark.parametrize("length", ["abc", "1.5", "12abc", "", "0x10"], ids=["word", "decimal", "trailing", "empty", "hex"])
def test_a_content_length_that_is_no_number_reads_as_no_body(api, length):
    tags = tag_count(api)
    headers = {"Authorization": f"Token {TOKEN}", "Content-Length": length, **JSON_BODY}
    status, body = raw("POST", "/tags/", headers, b'{"name": "never-made"}')
    assert (status, body.replace(b" ", b"")) == (400, b'{"name":["Thisfieldisrequired."]}')
    assert raw("GET", "/tags/", headers)[0] == 200
    assert tag_count(api) == tags
