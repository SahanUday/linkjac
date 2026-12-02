"""The search preferences of the bookmark lists: sort, the shared and unread filters, applying them, saving them as the default, and the unread and shared marks on items."""

from urllib.parse import parse_qs, urlparse

import pytest

from conftest import BASE_URL
from ui import bookmark_items, items_of, open_list, region, soon

SORTS = ["Added ↑", "Added ↓", "Modified ↑", "Modified ↓", "Title ↑", "Title ↓"]


def titles(ui):
    return [row[0] for row in items_of(ui)]


def open_preferences(ui):
    box = ui.get_by_role("combobox")  # the only select on the page; its label is not found by name when the address holds a sort (the original gives two fields one id)
    if not box.is_visible():
        ui.get_by_role("button", name="Search preferences").click()
    return box


def choose(ui, sort=None, shared=None, unread=None):
    """Opens the menu and sets what is given, by the labels the menu shows."""
    box = open_preferences(ui)
    if sort:
        box.select_option(label=sort)
    if shared:
        ui.get_by_role("radiogroup", name="Shared filter").get_by_label(shared, exact=True).check()
    if unread:
        ui.get_by_role("radiogroup", name="Unread filter").get_by_label(unread, exact=True).check()


def query_of(ui):
    return {k: v[0] for k, v in parse_qs(urlparse(ui.url).query).items()}


def apply(ui, **chosen):
    choose(ui, **chosen)
    ui.get_by_role("button", name="Apply").click()
    ui.wait_for_load_state("networkidle")


def save_as_default(ui, **chosen):
    choose(ui, **chosen)
    ui.get_by_role("button", name="Save as default").click()
    ui.wait_for_load_state("networkidle")


def three_of(client, unique):
    """Three bookmarks of one tag, added in the order Banana, apple, Cherry; Banana unread, Cherry unread and shared, apple shared."""
    tag = f"{unique}-p"
    made = []
    for fields in ({"title": "Banana", "unread": True}, {"title": "apple", "shared": True}, {"title": "Cherry", "unread": True, "shared": True}):
        response = client.post("/bookmarks/", params={"disable_scraping": "", "disable_html_snapshot": ""}, json={"url": f"https://example.com/{unique}/{len(made)}", "tag_names": [tag], **fields})
        assert response.status_code == 201, response.text
        made.append(response.json())
    return tag, *made


@pytest.fixture
def three(api, unique):
    found = three_of(api, unique)
    yield found
    for made in found[1:]:
        api.delete(f"/bookmarks/{made['id']}/")


@pytest.fixture
def three_sharing(sharing_api, unique):
    found = three_of(sharing_api, unique)
    yield found
    for made in found[1:]:
        sharing_api.delete(f"/bookmarks/{made['id']}/")


@pytest.fixture(autouse=True)
def default_preferences_after(ui):
    """A check that saved defaults leaves the account as it found it."""
    yield
    ui.goto(f"{BASE_URL}/bookmarks")
    ui.wait_for_load_state("networkidle")
    save_as_default(ui, sort="Added ↓", shared="Off", unread="Off")


def test_the_menu_offers_a_sort_and_two_filters(ui):
    ui.goto(f"{BASE_URL}/bookmarks")
    box = open_preferences(ui)
    assert [o.inner_text() for o in box.locator("option").all()] == SORTS
    assert box.input_value() == "added_desc"
    for group, wanted in (("Shared filter", ["Off", "Shared", "Unshared"]), ("Unread filter", ["Off", "Unread", "Read"])):
        radios = ui.get_by_role("radiogroup", name=group).get_by_role("radio")
        assert [radios.nth(i).evaluate("e => e.labels[0].innerText").strip() for i in range(radios.count())] == wanted
        assert ui.get_by_role("radiogroup", name=group).get_by_label("Off", exact=True).is_checked()
    assert ui.get_by_role("button", name="Apply").count() == 1 and ui.get_by_role("button", name="Save as default").count() == 1


@pytest.mark.parametrize(
    "sort, expected",
    [
        ("Added ↑", ["Banana", "apple", "Cherry"]),
        ("Added ↓", ["Cherry", "apple", "Banana"]),
        ("Title ↑", ["apple", "Banana", "Cherry"]),
        ("Title ↓", ["Cherry", "Banana", "apple"]),
    ],
)
def test_a_sort_applied_from_the_menu_orders_the_list(ui, three, sort, expected):
    tag = three[0]
    open_list(ui, tag)
    apply(ui, sort=sort)
    soon(lambda: titles(ui), expected)


def test_modified_sorts_follow_the_date_a_bookmark_was_changed(ui, api, three):
    tag, banana, apple, cherry = three
    assert api.patch(f"/bookmarks/{banana['id']}/", json={"notes": "touched"}).status_code == 200
    open_list(ui, tag)
    apply(ui, sort="Modified ↓")
    soon(lambda: titles(ui), ["Banana", "Cherry", "apple"])
    apply(ui, sort="Modified ↑")
    soon(lambda: titles(ui), ["apple", "Cherry", "Banana"])


@pytest.mark.parametrize(
    "shared, unread, expected",
    [
        ("Shared", None, ["Cherry", "apple"]),
        ("Unshared", None, ["Banana"]),
        (None, "Unread", ["Cherry", "Banana"]),
        (None, "Read", ["apple"]),
        ("Shared", "Unread", ["Cherry"]),
        ("Unshared", "Read", []),
    ],
)
def test_the_filters_narrow_the_list(ui, three, shared, unread, expected):
    open_list(ui, three[0])
    apply(ui, shared=shared, unread=unread)
    soon(lambda: titles(ui), expected)


def test_applying_keeps_the_search_and_puts_only_the_changed_choices_in_the_address(ui, three):
    tag = three[0]
    open_list(ui, tag)
    apply(ui, sort="Title ↑", unread="Unread")
    assert query_of(ui) == {"q": f"#{tag}", "sort": "title_asc", "unread": "yes"}
    soon(lambda: titles(ui), ["Banana", "Cherry"])


def test_the_menu_shows_what_the_address_asks_for(ui, three):
    open_list(ui, three[0], extra="&sort=title_desc&shared=no&unread=yes")
    box = open_preferences(ui)
    assert box.input_value() == "title_desc"
    assert ui.get_by_role("radiogroup", name="Shared filter").get_by_label("Unshared", exact=True).is_checked()
    assert ui.get_by_role("radiogroup", name="Unread filter").get_by_label("Unread", exact=True).is_checked()


def test_unknown_choices_in_the_address_are_ignored(ui, three):
    open_list(ui, three[0], extra="&sort=bogus&shared=bogus&unread=bogus")
    soon(lambda: titles(ui), ["Cherry", "apple", "Banana"])


def test_saving_as_default_changes_the_plain_list_and_leaves_the_address_clean(ui, three):
    tag = three[0]
    open_list(ui, tag)
    save_as_default(ui, sort="Title ↑", unread="Unread")
    assert query_of(ui) == {"q": f"#{tag}"}
    soon(lambda: titles(ui), ["Banana", "Cherry"])
    open_list(ui, tag)
    soon(lambda: titles(ui), ["Banana", "Cherry"])
    box = open_preferences(ui)
    assert box.input_value() == "title_asc"
    assert ui.get_by_role("radiogroup", name="Unread filter").get_by_label("Unread", exact=True).is_checked()


def test_a_choice_in_the_address_wins_over_the_saved_default(ui, three):
    tag = three[0]
    open_list(ui, tag)
    save_as_default(ui, sort="Title ↑", unread="Unread")
    open_list(ui, tag, extra="&sort=added_desc&unread=off")
    soon(lambda: titles(ui), ["Cherry", "apple", "Banana"])


def test_applying_the_saved_default_again_leaves_it_out_of_the_address(ui, three):
    tag = three[0]
    open_list(ui, tag)
    save_as_default(ui, sort="Title ↑")
    open_list(ui, tag)
    apply(ui, sort="Title ↑")
    assert query_of(ui) == {"q": f"#{tag}"}


def test_the_archived_list_has_the_menu_too(ui, api, three):
    tag, banana, apple, cherry = three
    for made in (banana, apple, cherry):
        assert api.post(f"/bookmarks/{made['id']}/archive/").status_code == 204
    open_list(ui, tag, archived=True)
    apply(ui, sort="Title ↑", shared="Shared")
    assert urlparse(ui.url).path == "/bookmarks/archived"
    soon(lambda: titles(ui), ["apple", "Cherry"])


def test_an_unread_bookmark_has_a_mark_that_asks_before_it_makes_the_bookmark_read(ui, api, three):
    tag, banana, apple, cherry = three
    open_list(ui, tag)
    assert bookmark_items(ui).filter(has_text="apple").get_by_role("button", name="Unread").count() == 0
    mark = bookmark_items(ui).filter(has_text="Banana").get_by_role("button", name="Unread")
    mark.click()
    ui.get_by_role("alertdialog", name="Mark as read?").get_by_role("button", name="Cancel").click()
    assert api.get(f"/bookmarks/{banana['id']}/").json()["unread"] is True
    mark.click()
    ui.get_by_role("alertdialog", name="Mark as read?").get_by_role("button", name="Confirm").click()
    soon(lambda: api.get(f"/bookmarks/{banana['id']}/").json()["unread"], False)
    soon(lambda: bookmark_items(ui).filter(has_text="Banana").get_by_role("button", name="Unread").count(), 0)
    assert api.get(f"/bookmarks/{cherry['id']}/").json()["unread"] is True


def test_a_bookmark_marked_read_leaves_a_list_of_the_unread_ones_and_the_address_stays(ui, three):
    tag = three[0]
    open_list(ui, tag, extra="&unread=yes")
    bookmark_items(ui).filter(has_text="Banana").get_by_role("button", name="Unread").click()
    ui.get_by_role("alertdialog", name="Mark as read?").get_by_role("button", name="Confirm").click()
    soon(lambda: titles(ui), ["Cherry"])
    assert query_of(ui) == {"q": f"#{tag}", "unread": "yes"}


def test_a_shared_bookmark_has_a_mark_that_asks_before_it_stops_sharing(sharing_page, sharing_api, three_sharing):
    ui, api = sharing_page, sharing_api
    tag, banana, apple, cherry = three_sharing
    open_list(ui, tag)
    assert bookmark_items(ui).filter(has_text="Banana").get_by_role("button", name="Shared").count() == 0
    mark = bookmark_items(ui).filter(has_text="apple").get_by_role("button", name="Shared")
    mark.click()
    ui.get_by_role("alertdialog", name="Unshare?").get_by_role("button", name="Cancel").click()
    assert api.get(f"/bookmarks/{apple['id']}/").json()["shared"] is True
    mark.click()
    ui.get_by_role("alertdialog", name="Unshare?").get_by_role("button", name="Confirm").click()
    soon(lambda: api.get(f"/bookmarks/{apple['id']}/").json()["shared"], False)
    soon(lambda: bookmark_items(ui).filter(has_text="apple").get_by_role("button", name="Shared").count(), 0)
    assert api.get(f"/bookmarks/{cherry['id']}/").json()["shared"] is True


def test_saving_as_default_shows_in_the_profile_the_api_gives(ui, api, three):
    open_list(ui, three[0])
    save_as_default(ui, sort="Title ↓", shared="Unshared", unread="Read")
    assert api.get("/user/profile/").json()["search_preferences"] == {"sort": "title_desc", "shared": "no", "unread": "no"}


def test_marking_read_and_unsharing_leave_the_date_changed_alone(sharing_page, sharing_api, three_sharing):
    ui, api = sharing_page, sharing_api
    tag, banana, apple, cherry = three_sharing
    before = api.get(f"/bookmarks/{cherry['id']}/").json()["date_modified"]
    open_list(ui, tag)
    bookmark_items(ui).filter(has_text="Cherry").get_by_role("button", name="Unread").click()
    ui.get_by_role("alertdialog", name="Mark as read?").get_by_role("button", name="Confirm").click()
    soon(lambda: api.get(f"/bookmarks/{cherry['id']}/").json()["unread"], False)
    bookmark_items(ui).filter(has_text="Cherry").get_by_role("button", name="Shared").click()
    ui.get_by_role("alertdialog", name="Unshare?").get_by_role("button", name="Confirm").click()
    soon(lambda: api.get(f"/bookmarks/{cherry['id']}/").json()["shared"], False)
    assert api.get(f"/bookmarks/{cherry['id']}/").json()["date_modified"] == before


def link_query(link):
    return {k: v[0] for k, v in parse_qs(urlparse(link.get_attribute("href")).query).items()}


def test_a_tag_link_adds_the_tag_to_the_search_and_keeps_the_choices(ui, make_bookmark, unique):
    tag = f"{unique}-k"
    make_bookmark(title=f"needle {unique}", tag_names=[tag], unread=True)
    ui.goto(f"{BASE_URL}/bookmarks?q=needle&sort=title_asc&unread=yes&shared=no")
    wanted = {"q": f"needle #{tag}", "sort": "title_asc", "unread": "yes", "shared": "no"}
    assert link_query(region(ui, "Tags").get_by_role("link", name=tag, exact=False)) == wanted
    assert link_query(bookmark_items(ui).first.get_by_role("link", name=tag, exact=False)) == wanted


def test_following_a_tag_link_keeps_the_sort_and_the_filters(ui, make_bookmark, unique):
    tag = f"{unique}-f"
    make_bookmark(title=f"b {unique}", tag_names=[tag], unread=True)
    make_bookmark(title=f"a {unique}", tag_names=[tag], unread=True)
    make_bookmark(title=f"c {unique} read", tag_names=[tag])
    ui.goto(f"{BASE_URL}/bookmarks?q={unique}&sort=title_asc&unread=yes")
    region(ui, "Tags").get_by_role("link", name=tag, exact=False).click()
    ui.wait_for_url(f"**{tag}**")
    assert titles(ui) == [f"a {unique}", f"b {unique}"]
    assert query_of(ui)["sort"] == "title_asc" and query_of(ui)["unread"] == "yes"


def test_a_tag_link_puts_an_or_search_in_parentheses(ui, make_bookmark, unique):
    tag = f"{unique}-o"
    make_bookmark(title=f"alpha {unique}", tag_names=[tag])
    ui.goto(f"{BASE_URL}/bookmarks?q=alpha+or+{unique}")
    assert link_query(region(ui, "Tags").get_by_role("link", name=tag, exact=False))["q"] == f"(alpha or {unique}) #{tag}"
    ui.goto(f"{BASE_URL}/bookmarks?q=(alpha+or+{unique})+and+{unique}")
    assert link_query(region(ui, "Tags").get_by_role("link", name=tag, exact=False))["q"] == f"(alpha or {unique}) and {unique} #{tag}"
