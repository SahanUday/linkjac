"""Bulk edit on the bookmark lists: the bar, the choice of items, the question before it runs, and what each action does.

The controls are found by what the original gives them: the button "Bulk edit", the bar `.bulk-edit-bar` with its select-all box, the select `bulk_action`,
the tag field "Tag names...", the button `bulk_execute` ("Execute") and the box "All N bookmarks"; each item has a checkbox.
"""

import re

import pytest

from conftest import BASE_URL, FIXTURE, QUIET
from ui import bookmark_items, expected_gap_on_port, items_of, open_list, soon

MAIN_ACTIONS = ["Archive", "Delete", "Add tags", "Remove tags", "Mark as read", "Mark as unread", "Refresh from website", "Create HTML snapshot"]
PAGE_SIZE = 30


def make_many(client, unique, count, tag=None, **fields):
    """`count` bookmarks titled `b00 <unique>`... of one tag, newest last; returns their titles."""
    titles = []
    for i in range(count):
        title = f"b{i:02d} {unique}"
        body = {"url": f"https://example.com/{unique}/{i}", "title": title, "tag_names": [tag or unique], **fields}
        response = client.post("/bookmarks/", params=QUIET, json=body)
        assert response.status_code == 201, response.text
        titles.append(title)
    return titles


def state_of(client, tag):
    """{title: (unread, archived, shared, sorted tag names)} of every bookmark of the tag, archived or not."""
    found = {}
    for path in ("/bookmarks/", "/bookmarks/archived/"):
        for b in client.get(path, params={"q": f"#{tag}", "limit": 100}).json()["results"]:
            found[b["title"]] = (b["unread"], b["is_archived"], b["shared"], sorted(b["tag_names"]))
    return found


def open_bulk(page, tag, archived=False, extra=""):
    """Opens the list narrowed to one tag and the bulk edit bar."""
    open_list(page, tag, archived, extra)
    page.wait_for_load_state("networkidle")
    bookmark_items(page).first.wait_for()
    page.get_by_role("button", name="Bulk edit").click()
    page.locator("button[name=bulk_execute]").wait_for()


def action_select(page):
    return page.locator("select[name=bulk_action]")


def execute_button(page):
    return page.locator("button[name=bulk_execute]")


def pick(page, titles):
    for title in titles:
        bookmark_items(page).filter(has_text=title).get_by_role("checkbox").set_checked(True, force=True)


def select_all_box(page):
    return page.locator(".bulk-edit-bar").get_by_role("checkbox").first


def run(page, action, titles=(), tags=None, across=False):
    """Picks the action and the items (or all of them), presses Execute and confirms."""
    action_select(page).select_option(label=action)
    if tags is not None:
        page.get_by_placeholder("Tag names...").fill(tags)
    pick(page, titles)
    if across:
        select_all_box(page).set_checked(True, force=True)
        page.get_by_role("checkbox", name=re.compile(r"All \d+ bookmarks")).set_checked(True, force=True)
    execute_button(page).click()
    page.get_by_role("alertdialog", name="Are you sure?").get_by_role("button", name="Confirm").click()
    page.wait_for_load_state("networkidle")


def options_of(page):
    return action_select(page).locator("option").all_inner_texts()


# ---- the bar ----

def test_the_bar_and_the_checkboxes_are_shut_until_bulk_edit_opens_them_and_close_again(ui, make_bookmark, unique):
    make_bookmark(title=f"One {unique}", tag_names=[unique])
    open_list(ui, unique)
    ui.wait_for_load_state("networkidle")
    bookmark_items(ui).first.wait_for()
    assert not execute_button(ui).is_visible()
    assert bookmark_items(ui).first.get_by_role("checkbox").count() == 0
    ui.get_by_role("button", name="Bulk edit").click()
    assert execute_button(ui).is_visible()
    assert bookmark_items(ui).first.get_by_role("checkbox").count() == 1
    ui.get_by_role("button", name="Bulk edit").click()
    assert not execute_button(ui).is_visible()
    assert bookmark_items(ui).first.get_by_role("checkbox").count() == 0


def test_a_reload_shuts_the_bar(ui, make_bookmark, unique):
    make_bookmark(title=f"One {unique}", tag_names=[unique])
    open_bulk(ui, unique)
    ui.reload()
    ui.wait_for_load_state("networkidle")
    bookmark_items(ui).first.wait_for()
    assert not execute_button(ui).is_visible()


def test_the_main_list_offers_its_actions_in_order_and_the_first_is_chosen(ui, make_bookmark, unique):
    make_bookmark(title=f"One {unique}", tag_names=[unique])
    open_bulk(ui, unique)
    assert options_of(ui) == MAIN_ACTIONS
    assert action_select(ui).evaluate("e => e.selectedOptions[0].innerText.trim()") == "Archive"
    assert execute_button(ui).inner_text().strip() == "Execute"


def test_the_archived_list_offers_unarchive_in_place_of_archive(ui, api, make_bookmark, unique):
    made = make_bookmark(title=f"Old {unique}", tag_names=[unique])
    assert api.post(f"/bookmarks/{made['id']}/archive/").status_code == 204
    open_bulk(ui, unique, archived=True)
    assert options_of(ui) == ["Unarchive"] + MAIN_ACTIONS[1:]


def test_an_account_with_sharing_on_is_offered_share_and_unshare_after_mark_as_unread(sharing_page, sharing_api, unique):
    make_many(sharing_api, unique, 1)
    open_bulk(sharing_page, unique)
    assert options_of(sharing_page) == MAIN_ACTIONS[:6] + ["Share", "Unshare"] + MAIN_ACTIONS[6:]


@expected_gap_on_port("GAP-052")
def test_the_shared_list_has_no_bulk_edit_button(sharing_page, sharing_api, unique):
    make_many(sharing_api, unique, 1, shared=True)
    sharing_page.goto(f"{BASE_URL}/bookmarks/shared?q=%23{unique}")
    sharing_page.get_by_role("heading", name="Shared bookmarks", level=1).wait_for()
    sharing_page.wait_for_load_state("networkidle")
    assert sharing_page.get_by_role("button", name="Bulk edit").count() == 0


def test_execute_waits_for_a_checked_item(ui, make_bookmark, unique):
    title = f"One {unique}"
    make_bookmark(title=title, tag_names=[unique])
    open_bulk(ui, unique)
    assert execute_button(ui).is_disabled()
    pick(ui, [title])
    assert execute_button(ui).is_enabled()
    bookmark_items(ui).filter(has_text=title).get_by_role("checkbox").set_checked(False, force=True)
    assert execute_button(ui).is_disabled()


def test_the_tag_field_shows_for_adding_and_removing_tags_only(ui, make_bookmark, unique):
    make_bookmark(title=f"One {unique}", tag_names=[unique])
    open_bulk(ui, unique)
    field = ui.get_by_placeholder("Tag names...")
    assert not field.is_visible()
    for action, shown in (("Add tags", True), ("Mark as read", False), ("Remove tags", True), ("Delete", False)):
        action_select(ui).select_option(label=action)
        assert field.is_visible() == shown, action


# ---- choosing items ----

def test_select_all_checks_the_page_and_offers_every_bookmark_of_the_search(ui, api, unique):
    titles = make_many(api, unique, PAGE_SIZE + 2)
    try:
        open_bulk(ui, unique)
        across = ui.get_by_role("checkbox", name=re.compile(r"All \d+ bookmarks"))
        assert across.count() == 0 or not across.is_visible()
        select_all_box(ui).set_checked(True, force=True)
        assert len(bookmark_items(ui).get_by_role("checkbox").evaluate_all("l => l.filter(e => e.checked)")) == PAGE_SIZE
        assert ui.get_by_role("checkbox", name=f"All {len(titles)} bookmarks").is_visible()
        bookmark_items(ui).nth(3).get_by_role("checkbox").set_checked(False, force=True)
        assert not select_all_box(ui).is_checked()
        assert not across.is_visible()
        bookmark_items(ui).nth(3).get_by_role("checkbox").set_checked(True, force=True)
        assert select_all_box(ui).is_checked()
        assert ui.get_by_role("checkbox", name=f"All {len(titles)} bookmarks").is_visible()
        select_all_box(ui).set_checked(False, force=True)
        assert bookmark_items(ui).get_by_role("checkbox").evaluate_all("l => l.filter(e => e.checked).length") == 0
        assert execute_button(ui).is_disabled()
    finally:
        for b in api.get("/bookmarks/", params={"q": f"#{unique}", "limit": 100}).json()["results"]:
            api.delete(f"/bookmarks/{b['id']}/")


# ---- the question ----

def test_cancel_and_escape_close_the_question_and_change_nothing_and_keep_the_choice(ui, api, make_bookmark, unique):
    title = f"One {unique}"
    made = make_bookmark(title=title, tag_names=[unique])
    open_bulk(ui, unique)
    action_select(ui).select_option(label="Delete")
    pick(ui, [title])
    execute_button(ui).click()
    dialog = ui.get_by_role("alertdialog", name="Are you sure?")
    assert dialog.get_by_role("button", name="Cancel").is_visible() and dialog.get_by_role("button", name="Confirm").is_visible()
    dialog.get_by_role("button", name="Cancel").click()
    dialog.wait_for(state="detached")
    assert bookmark_items(ui).filter(has_text=title).get_by_role("checkbox").is_checked()
    execute_button(ui).click()
    assert dialog.count() == 1
    ui.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert api.get(f"/bookmarks/{made['id']}/").status_code == 200


def test_even_marking_as_read_asks_first(ui, make_bookmark, unique):
    title = f"One {unique}"
    make_bookmark(title=title, tag_names=[unique], unread=True)
    open_bulk(ui, unique)
    action_select(ui).select_option(label="Mark as read")
    pick(ui, [title])
    execute_button(ui).click()
    assert ui.get_by_role("alertdialog", name="Are you sure?").count() == 1


# ---- what each action does to the checked items and to nothing else ----

def three_of_five(api, unique, **fields):
    titles = make_many(api, unique, 5, **fields)
    return titles, titles[:3], titles[3:]


@pytest.mark.parametrize("action,field,before,after", [
    ("Archive", 1, False, True),
    ("Mark as read", 0, True, False),
    ("Mark as unread", 0, False, True),
])
def test_an_action_changes_the_checked_items_only(ui, api, unique, action, field, before, after):
    fields = {"unread": True} if action == "Mark as read" else {}
    titles, chosen, rest = three_of_five(api, unique, **fields)
    try:
        open_bulk(ui, unique)
        run(ui, action, chosen)
        soon(lambda: [state_of(api, unique)[t][field] for t in titles], [after] * 3 + [before] * 2)
    finally:
        wipe(api, unique)


def wipe(client, tag):
    for path in ("/bookmarks/", "/bookmarks/archived/"):
        for b in client.get(path, params={"q": f"#{tag}", "limit": 100}).json()["results"]:
            client.delete(f"/bookmarks/{b['id']}/")


def test_unarchive_brings_the_checked_items_back(ui, api, unique):
    titles, chosen, rest = three_of_five(api, unique)
    try:
        for b in api.get("/bookmarks/", params={"q": f"#{unique}", "limit": 100}).json()["results"]:
            assert api.post(f"/bookmarks/{b['id']}/archive/").status_code == 204
        open_bulk(ui, unique, archived=True)
        run(ui, "Unarchive", chosen)
        soon(lambda: [state_of(api, unique)[t][1] for t in titles], [False] * 3 + [True] * 2)
    finally:
        wipe(api, unique)


def test_delete_removes_the_checked_items_only(ui, api, unique):
    titles, chosen, rest = three_of_five(api, unique)
    try:
        open_bulk(ui, unique)
        run(ui, "Delete", chosen)
        soon(lambda: sorted(state_of(api, unique)), sorted(rest))
        soon(lambda: bookmark_items(ui).count(), len(rest))
        assert sorted(r[0] for r in items_of(ui)) == sorted(rest)
    finally:
        wipe(api, unique)


@pytest.mark.parametrize("action,before,after", [("Share", False, True), ("Unshare", True, False)])
def test_share_and_unshare_change_the_checked_items_only(sharing_page, sharing_api, unique, action, before, after):
    titles = make_many(sharing_api, unique, 5, shared=before)
    try:
        open_bulk(sharing_page, unique)
        run(sharing_page, action, titles[:3])
        soon(lambda: [state_of(sharing_api, unique)[t][2] for t in titles], [after] * 3 + [before] * 2)
    finally:
        wipe(sharing_api, unique)


def test_add_tags_adds_them_to_the_checked_items_and_creates_the_tags(ui, api, unique):
    titles, chosen, rest = three_of_five(api, unique)
    first, second = f"new-{unique}", f"Second-{unique}"
    try:
        open_bulk(ui, unique)
        run(ui, "Add tags", chosen, tags=f"{first} {second}")
        soon(lambda: [state_of(api, unique)[t][3] for t in titles], [sorted([unique, first, second])] * 3 + [[unique]] * 2)
        assert {first, second} <= {t["name"] for t in api.get("/tags/", params={"limit": 100}).json()["results"]}
    finally:
        wipe(api, unique)


def test_adding_a_tag_a_bookmark_has_already_leaves_that_bookmark_as_it_was(ui, api, unique):
    titles = make_many(api, unique, 3)
    has = f"has-{unique}"
    try:
        first = api.get("/bookmarks/", params={"q": f"#{unique}", "limit": 100}).json()["results"]
        assert api.patch(f"/bookmarks/{first[0]['id']}/", json={"tag_names": [unique, has]}).status_code == 200
        open_bulk(ui, unique)
        run(ui, "Add tags", titles, tags=f"{has.upper()} {has}")
        soon(lambda: sorted(state_of(api, unique)[t][3] == sorted([unique, has]) for t in titles), [True, True, True])
        assert sum(1 for t in api.get("/tags/", params={"limit": 100}).json()["results"] if t["name"].lower() == has) == 1
    finally:
        wipe(api, unique)


def test_remove_tags_takes_the_named_tags_off_whatever_their_case_and_makes_one_that_was_missing(ui, api, unique):
    titles = make_many(api, unique, 5)
    extra, absent = f"extra-{unique}", f"absent-{unique}"
    try:
        for b in api.get("/bookmarks/", params={"q": f"#{unique}", "limit": 100}).json()["results"]:
            assert api.patch(f"/bookmarks/{b['id']}/", json={"tag_names": [unique, extra]}).status_code == 200
        open_bulk(ui, unique)
        run(ui, "Remove tags", titles[:3], tags=f"{extra.upper()} {absent}")
        soon(lambda: [state_of(api, unique)[t][3] for t in titles], [[unique]] * 3 + [sorted([unique, extra])] * 2)
        assert absent in {t["name"] for t in api.get("/tags/", params={"limit": 100}).json()["results"]}
    finally:
        wipe(api, unique)


def test_adding_no_tags_changes_nothing_and_raises_no_error(ui, api, unique):
    titles, chosen, rest = three_of_five(api, unique)
    try:
        open_bulk(ui, unique)
        run(ui, "Add tags", chosen, tags="")
        assert ui.get_by_role("button", name="Bulk edit").is_visible()
        assert state_of(api, unique) == {t: (False, False, False, [unique]) for t in titles}
    finally:
        wipe(api, unique)


@pytest.mark.parametrize("action,tags", [("Archive", None), ("Mark as read", None), ("Add tags", "stamp"), ("Remove tags", "stamp")])
def test_an_action_moves_the_modified_date_of_the_checked_items_only(ui, api, unique, action, tags):
    titles = make_many(api, unique, 3, unread=True)

    def dates():
        found = {}
        for path in ("/bookmarks/", "/bookmarks/archived/"):
            for b in api.get(path, params={"q": f"#{unique}", "limit": 100}).json()["results"]:
                found[b["title"]] = b["date_modified"]
        return found

    try:
        before = dates()
        import time
        time.sleep(1.1)
        open_bulk(ui, unique)
        run(ui, action, titles[:2], tags=tags)
        soon(lambda: [dates()[t] > before[t] for t in titles], [True, True, False])
    finally:
        wipe(api, unique)


# ---- after it ran ----

def test_after_an_action_the_page_keeps_its_address_clears_the_choice_and_keeps_the_bar_open(ui, api, unique):
    titles = make_many(api, unique, 4)
    try:
        open_bulk(ui, unique, extra="&sort=title_asc")
        before = ui.url
        run(ui, "Mark as unread", titles[:2])
        soon(lambda: [state_of(api, unique)[t][0] for t in titles], [True, True, False, False])
        assert ui.url == before
        assert execute_button(ui).is_visible() and execute_button(ui).is_disabled()
        assert bookmark_items(ui).get_by_role("checkbox").evaluate_all("l => l.filter(e => e.checked).length") == 0
        soon(lambda: bookmark_items(ui).count(), len(titles))
        assert [r[0] for r in items_of(ui)] == titles
    finally:
        wipe(api, unique)


def test_all_bookmarks_of_the_search_are_acted_on_across_the_pages(ui, api, unique):
    titles = make_many(api, unique, PAGE_SIZE + 2)
    try:
        open_bulk(ui, unique)
        run(ui, "Archive", across=True)
        soon(lambda: sum(v[1] for v in state_of(api, unique).values()), len(titles))
        soon(lambda: bookmark_items(ui).count(), 0)
    finally:
        wipe(api, unique)


def test_without_all_bookmarks_only_the_checked_items_of_the_page_are_acted_on(ui, api, unique):
    titles = make_many(api, unique, PAGE_SIZE + 2)
    try:
        open_bulk(ui, unique)
        action_select(ui).select_option(label="Archive")
        select_all_box(ui).set_checked(True, force=True)
        execute_button(ui).click()
        ui.get_by_role("alertdialog", name="Are you sure?").get_by_role("button", name="Confirm").click()
        ui.wait_for_load_state("networkidle")
        soon(lambda: sum(v[1] for v in state_of(api, unique).values()), PAGE_SIZE)
    finally:
        wipe(api, unique)


def test_a_page_left_empty_by_an_action_stays_at_its_address_with_no_items(ui, api, unique):
    titles = make_many(api, unique, PAGE_SIZE + 2)
    try:
        open_bulk(ui, unique, extra="&page=2")
        before = ui.url
        run(ui, "Archive", across=True)
        soon(lambda: sum(v[1] for v in state_of(api, unique).values()), len(titles))
        soon(lambda: bookmark_items(ui).count(), 0)
        assert ui.url == before
    finally:
        wipe(api, unique)


# ---- the two that ask the background workers ----

def test_refresh_reads_the_title_and_description_from_the_page_again(jobs_page, jobs_api, unique):
    response = jobs_api.post("/bookmarks/", params=QUIET, json={"url": f"{FIXTURE}/page?{unique}", "title": f"Mine {unique}", "description": "Mine", "tag_names": [unique]})
    assert response.status_code == 201, response.text
    other = jobs_api.post("/bookmarks/", params=QUIET, json={"url": f"{FIXTURE}/page?{unique}o", "title": f"Other {unique}", "description": "Other", "tag_names": [unique]}).json()
    try:
        open_bulk(jobs_page, unique)
        run(jobs_page, "Refresh from website", [f"Mine {unique}"])
        soon(lambda: (jobs_api.get(f"/bookmarks/{response.json()['id']}/").json()["title"], jobs_api.get(f"/bookmarks/{response.json()['id']}/").json()["description"]), ("Fixture page", "About the fixture"), 40)
        assert jobs_api.get(f"/bookmarks/{other['id']}/").json()["title"] == f"Other {unique}"
    finally:
        wipe(jobs_api, unique)


def test_create_html_snapshot_adds_a_snapshot_to_the_checked_items_only(jobs_page, jobs_api, unique):
    made = [jobs_api.post("/bookmarks/", params=QUIET, json={"url": f"{FIXTURE}/page?{unique}{n}", "title": f"s{n} {unique}", "tag_names": [unique]}).json() for n in range(2)]
    try:
        open_bulk(jobs_page, unique)
        run(jobs_page, "Create HTML snapshot", [f"s0 {unique}"])

        def statuses():
            return [[a["status"] for a in jobs_api.get(f"/bookmarks/{m['id']}/assets/").json()["results"]] for m in made]

        soon(statuses, [["complete"], []], 40)
    finally:
        wipe(jobs_api, unique)
