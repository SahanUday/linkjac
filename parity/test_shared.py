"""The shared list: what an account that turned sharing on shows to the others, in the API and on the shared page, with the ?user= filter. Sharing is turned on in the settings page; parity4 holds it from the start, parity5 turns it on and off."""

import pytest

from conftest import BASE_URL, QUIET
from test_ui_settings import open_settings, save, set_value, settings  # noqa: F401 (settings is a fixture)
from ui import expected_gap_on_port as expected_gap, items_of, region


def make(client, title, tag, shared):
    response = client.post("/bookmarks/", params=QUIET, json={"url": f"https://example.com/{tag}/{title.replace(' ', '-')}", "title": title, "tag_names": [tag], "shared": shared})
    assert response.status_code == 201, response.text
    return response.json()


def shared_titles(client, tag, **params):
    response = client.get("/bookmarks/shared/", params={"q": f"#{tag}", "sort": "title_asc", **params})
    assert response.status_code == 200, response.text
    return [row["title"] for row in response.json()["results"]]


@pytest.fixture
def held(sharing_api, unique):
    """A shared and a private bookmark of the account that has sharing on, under one tag."""
    tag = f"{unique}-sh"
    made = [make(sharing_api, "Held shared", tag, True), make(sharing_api, "Held private", tag, False)]
    yield tag
    for row in made:
        sharing_api.delete(f"/bookmarks/{row['id']}/")


def turn_on_sharing(page, public=False):
    open_settings(page)
    set_value(page, "enable_sharing", "check", True)
    if public:
        set_value(page, "enable_public_sharing", "check", True)
    save(page)


def test_another_account_sees_what_a_sharing_account_shared_and_not_what_it_kept_private(api, held):
    assert shared_titles(api, held) == ["Held shared"]


def test_the_account_that_shares_sees_its_own_shared_bookmarks_in_the_list(sharing_api, held):
    assert shared_titles(sharing_api, held) == ["Held shared"]


def test_the_items_of_the_shared_list_say_they_are_shared(api, held):
    row = api.get("/bookmarks/shared/", params={"q": f"#{held}"}).json()["results"][0]
    assert row["shared"] is True and row["title"] == "Held shared"


def test_an_account_without_sharing_shows_nothing(api, sharing_api, make_bookmark, unique):
    tag = f"{unique}-ns"
    make_bookmark(title="Kept to itself", tag_names=[tag], shared=True)
    assert shared_titles(sharing_api, tag) == []


def test_a_visitor_sees_nothing_while_sharing_is_not_public(anonymous, held):
    assert shared_titles(anonymous, held) == []


def test_a_visitor_sees_the_shared_bookmarks_of_an_account_with_public_sharing(settings, settings_api, anonymous, unique):
    tag = f"{unique}-pub"
    turn_on_sharing(settings, public=True)
    made = [make(settings_api, "Public shared", tag, True), make(settings_api, "Public private", tag, False)]
    try:
        assert shared_titles(anonymous, tag) == ["Public shared"]
    finally:
        for row in made:
            settings_api.delete(f"/bookmarks/{row['id']}/")


def test_switching_sharing_off_hides_the_shared_bookmarks_and_on_shows_them_again(settings, settings_api, api, unique):
    tag = f"{unique}-sw"
    made = [make(settings_api, "Switched", tag, True)]
    try:
        assert shared_titles(api, tag) == []
        turn_on_sharing(settings)
        assert shared_titles(api, tag) == ["Switched"]
        open_settings(settings)
        set_value(settings, "enable_sharing", "check", False)
        save(settings)
        assert shared_titles(api, tag) == []
    finally:
        for row in made:
            settings_api.delete(f"/bookmarks/{row['id']}/")


@expected_gap("GAP-052")
def test_the_user_filter_narrows_the_shared_list_to_one_account(settings, settings_api, sharing_api, api, unique):
    tag = f"{unique}-us"
    turn_on_sharing(settings)
    made = [(sharing_api, make(sharing_api, "From four", tag, True)), (settings_api, make(settings_api, "From five", tag, True))]
    try:
        assert shared_titles(api, tag) == ["From five", "From four"]
        assert shared_titles(api, tag, user="parity5") == ["From five"]
        assert shared_titles(api, tag, user="parity4") == ["From four"]
    finally:
        for client, row in made:
            client.delete(f"/bookmarks/{row['id']}/")


def test_an_unknown_user_in_the_filter_narrows_nothing(api, held):
    assert shared_titles(api, held, user="nobody-of-that-name") == ["Held shared"]


@expected_gap("GAP-052")
def test_the_shared_page_lists_what_others_shared_with_the_name_of_who_shared_it(ui, held):
    ui.goto(f"{BASE_URL}/bookmarks/shared?q=%23{held}")
    ui.get_by_role("heading", name="Shared bookmarks", level=1).wait_for()
    assert [row[0] for row in items_of(ui)] == ["Held shared"]
    assert region(ui, "Bookmark list").get_by_text("Shared by parity4").count() == 1


@expected_gap("GAP-052")
def test_the_shared_page_filters_by_user(settings, ui, settings_api, sharing_api, unique):
    tag = f"{unique}-pg"
    turn_on_sharing(settings)
    made = [(sharing_api, make(sharing_api, "Page four", tag, True)), (settings_api, make(settings_api, "Page five", tag, True))]
    try:
        ui.goto(f"{BASE_URL}/bookmarks/shared?q=%23{tag}&user=parity5")
        ui.get_by_role("heading", name="Shared bookmarks", level=1).wait_for()
        assert [row[0] for row in items_of(ui)] == ["Page five"]
    finally:
        for client, row in made:
            client.delete(f"/bookmarks/{row['id']}/")


@expected_gap("GAP-052")
def test_the_navigation_links_to_the_shared_page_only_for_an_account_with_sharing(sharing_page, ui):
    sharing_page.goto(f"{BASE_URL}/bookmarks")
    sharing_page.get_by_role("heading", name="Bookmarks", level=1).wait_for()
    assert sharing_page.locator("a[href=\"/bookmarks/shared\"]").count() >= 1
    ui.goto(f"{BASE_URL}/bookmarks")
    ui.get_by_role("heading", name="Bookmarks", level=1).wait_for()
    assert ui.locator("a[href=\"/bookmarks/shared\"]").count() == 0
