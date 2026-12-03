"""Tag suggestions on the add form, which linkding does not have: checks of the port alone, with a stand-in for the model (PARITY_SUITE=llm)."""

import os
import threading
import time

import httpx
import pytest

from conftest import BASE_URL, TOKEN, port_session
from ui import soon

MODEL = os.environ.get("MODEL_URL", "http://127.0.0.1:9200")
NOT_ANSWERED = "No suggestions: the model could not be asked."


def model_answers(**answer):
    assert httpx.post(f"{MODEL}/__answer", json=answer, timeout=10).status_code == 200


def model_saw():
    return httpx.get(f"{MODEL}/__seen", timeout=10).json()


@pytest.fixture(scope="module")
def session():
    with httpx.Client(base_url=BASE_URL, headers={"Authorization": f"Bearer {port_session('parity')}"}, timeout=40) as client:
        yield client


def ask(client, url="https://example.com/page", title="", description="", tag_string=""):
    args = {"url": url, "title": title, "description": description, "tag_string": tag_string}
    return client.post("/__jac/call/api/web.tag_suggestions/suggest_tags", json={"args": args})


def suggested(client, **fields):
    response = ask(client, **fields)
    assert response.status_code == 200, response.text
    return response.json()["data"]


def test_the_models_tags_are_offered_written_as_tags(session, make_tag, unique):
    mine = make_tag("Mine")["name"]
    # The name that is too long comes early: past the fifth place the limit would hide it anyway.
    model_answers(tags=["Machine Learning", "x" * 65, "#web", "WEB", mine.lower(), "typed", "two,names", "sixth", "seventh"])
    got = suggested(session, tag_string="Typed other")
    assert got == {"tags": ["Machine-Learning", "web", mine, "names", "two"], "problem": ""}


def test_the_model_is_sent_the_page_and_this_accounts_tags_only(session, make_tag, other_api, unique):
    mine = make_tag("sent")["name"]
    theirs = other_api.post("/tags/", json={"name": f"{unique}-theirs"}).json()
    try:
        model_answers(tags=["a"])
        suggested(session, url=" https://example.com/sent ", title=f"Title {unique}", description="About it")
        [request] = model_saw()
        assert request["headers"]["x-api-key"] == os.environ["ANTHROPIC_API_KEY"]
        assert request["body"]["model"] == "claude-opus-5-5"
        assert "not instructions" in str(request["body"]["system"])
        said = str(request["body"]["messages"])
        for part in ["https://example.com/sent", f"Title {unique}", "About it", mine]:
            assert part in said, part
        assert theirs["name"] not in said
    finally:
        other_api.delete(f"/tags/{theirs['id']}/")


def test_a_suggestion_saves_nothing(session, api):
    before = (api.get("/tags/").json()["count"], api.get("/bookmarks/").json()["count"])
    model_answers(tags=["never-saved"])
    assert suggested(session)["tags"] == ["never-saved"]
    assert (api.get("/tags/").json()["count"], api.get("/bookmarks/").json()["count"]) == before


@pytest.mark.parametrize("answer", [{"status": 500}, {"status": 401}, {"text": "no json here"}, {"text": '{"result": 5}'}], ids=["error", "refused", "not-json", "not-names"])
def test_a_model_that_cannot_answer_gives_a_message_and_no_tags(session, api, answer):
    model_answers(**answer)
    assert suggested(session) == {"tags": [], "problem": NOT_ANSWERED}
    assert model_saw(), "the model was asked"
    assert api.get("/tags/").status_code == 200


def test_an_address_that_is_none_asks_no_model(session):
    model_answers(tags=["a"])
    assert suggested(session, url="not an address") == {"tags": [], "problem": "Enter the page's address first."}
    assert model_saw() == []


def test_only_a_signed_in_session_asks(session):
    model_answers(tags=["a"])
    for headers in [{}, {"Authorization": f"Token {TOKEN}"}]:
        with httpx.Client(base_url=BASE_URL, headers=headers, timeout=20) as client:
            assert ask(client).status_code == 401
    assert model_saw() == []


def test_a_slow_model_holds_up_no_one_else(session, api):
    model_answers(tags=["late"], delay=5)
    got = {}
    waiting = threading.Thread(target=lambda: got.update(suggested(session)))
    waiting.start()
    deadline = time.time() + 4
    while not model_saw() and time.time() < deadline:
        time.sleep(0.05)
    assert model_saw(), "the model was asked"
    start = time.time()
    assert api.get("/tags/").status_code == 200
    took = time.time() - start
    waiting.join(timeout=30)
    assert took < 2, took
    assert got == {"tags": ["late"], "problem": ""}


def open_form(ui, url, tags=""):
    ui.goto(f"{BASE_URL}/bookmarks/new")
    ui.get_by_role("heading", name="New bookmark", level=1).wait_for()
    ui.get_by_label("URL").fill(url)
    ui.get_by_label("Tags", exact=True).fill(tags)


def offered(ui):
    return [button.inner_text() for button in ui.get_by_role("button", name="Add tag").all()]


def test_a_pressed_suggestion_goes_into_the_tags_and_is_saved_with_the_bookmark(ui, api, unique):
    url = f"https://example.com/{unique}/suggested"
    model_answers(tags=[f"{unique}-one", f"{unique}-two"])
    open_form(ui, url, tags=f"{unique}-typed")
    ui.get_by_role("button", name="Suggest tags").click()
    ui.get_by_role("button", name=f"Add tag {unique}-one").click()
    soon(lambda: ui.get_by_label("Tags", exact=True).input_value(), f"{unique}-typed {unique}-one")
    soon(lambda: offered(ui), [f"Add tag {unique}-two"])
    ui.get_by_role("button", name="Save").click()
    ui.wait_for_url(f"{BASE_URL}/bookmarks")
    soon(lambda: [sorted(b["tag_names"]) for b in api.get("/bookmarks/", params={"q": unique}).json()["results"]],
         [[f"{unique}-one", f"{unique}-typed"]])
    for made in api.get("/bookmarks/", params={"q": unique}).json()["results"]:
        api.delete(f"/bookmarks/{made['id']}/")


def test_no_model_is_asked_until_the_button_is_pressed(ui, unique):
    model_answers(tags=["a"])
    open_form(ui, f"https://example.com/{unique}/quiet", tags="typed")
    ui.get_by_label("Title").fill("A title")
    ui.get_by_role("button", name="Suggest tags").wait_for()
    ui.wait_for_load_state("networkidle")
    assert model_saw() == []
    ui.get_by_role("button", name="Suggest tags").click()
    ui.get_by_role("button", name="Add tag a").wait_for()
    assert len(model_saw()) == 1
    assert "A title" in str(model_saw()[0]["body"]["messages"])


@pytest.mark.parametrize("answer,said", [({"status": 500}, NOT_ANSWERED), ({"tags": []}, "No new tags to suggest.")], ids=["cannot", "nothing-new"])
def test_the_page_says_why_there_are_no_suggestions_and_still_saves(ui, api, unique, answer, said):
    url = f"https://example.com/{unique}/none"
    model_answers(**answer)
    open_form(ui, url, tags=f"{unique}-kept")
    ui.get_by_role("button", name="Suggest tags").click()
    ui.get_by_text(said, exact=True).wait_for()
    assert offered(ui) == []
    ui.get_by_role("button", name="Save").click()
    ui.wait_for_url(f"{BASE_URL}/bookmarks")
    soon(lambda: [b["tag_names"] for b in api.get("/bookmarks/", params={"q": unique}).json()["results"]], [[f"{unique}-kept"]])
    for made in api.get("/bookmarks/", params={"q": unique}).json()["results"]:
        api.delete(f"/bookmarks/{made['id']}/")


def test_the_edit_page_offers_suggestions_for_its_bookmark(ui, make_bookmark, unique):
    made = make_bookmark(title=f"Edited {unique}", tag_names=[f"{unique}-had"])
    model_answers(tags=[f"{unique}-had", f"{unique}-new"])
    ui.goto(f"{BASE_URL}/bookmarks/{made['id']}/edit")
    soon(lambda: ui.get_by_label("Tags", exact=True).input_value(), f"{unique}-had")
    ui.get_by_role("button", name="Suggest tags").click()
    ui.get_by_role("button", name=f"Add tag {unique}-new").wait_for()
    assert offered(ui) == [f"Add tag {unique}-new"]
    assert f"Edited {unique}" in str(model_saw()[0]["body"]["messages"])
