"""The settings page: every setting of the profile it holds, saving them, refusing a bad number, and the few settings whose effect on other pages is checked."""

import pytest

from conftest import BASE_URL
from ui import bookmark_items, items_of, region

PAGE = f"{BASE_URL}/settings/general"

# (id of the control without "id_", the label the page shows, its kind, default, a changed value). A select's values are the option labels.
SETTINGS = [
    ("theme", "Theme", "select", "Auto", "Dark"),
    ("bookmark_date_display", "Bookmark date format", "select", "Relative", "Absolute"),
    ("bookmark_description_display", "Bookmark description", "select", "Inline", "Separate"),
    ("bookmark_description_max_lines", "Bookmark description max lines", "number", "1", "3"),
    ("display_url", "Show bookmark URL", "check", False, True),
    ("permanent_notes", "Show notes permanently", "check", False, True),
    ("display_view_bookmark_action", "View", "check", True, False),
    ("display_edit_bookmark_action", "Edit", "check", True, False),
    ("display_archive_bookmark_action", "Archive", "check", True, False),
    ("display_remove_bookmark_action", "Remove", "check", True, False),
    ("bookmark_link_target", "Open bookmarks in", "select", "New page", "Same page"),
    ("items_per_page", "Items per page", "number", "30", "25"),
    ("sticky_pagination", "Sticky pagination", "check", False, True),
    ("collapse_side_panel", "Collapse side panel", "check", False, True),
    ("hide_bundles", "Hide bundles", "check", False, True),
    ("tag_search", "Tag search", "select", "Strict", "Lax"),
    ("legacy_search", "Enable legacy search", "check", False, True),
    ("tag_grouping", "Tag grouping", "select", "Alphabetical", "Disabled"),
    ("auto_tagging_rules", "Auto Tagging", "text", "", "example.com one two"),
    ("enable_favicons", "Enable Favicons", "check", False, True),
    ("enable_preview_images", "Enable Preview Images", "check", False, True),
    ("web_archive_integration", "Internet Archive integration", "select", "Disabled", "Enabled"),
    ("enable_sharing", "Enable bookmark sharing", "check", False, True),
    ("enable_public_sharing", "Enable public bookmark sharing", "check", False, True),
    ("enable_automatic_html_snapshots", "Automatically create HTML snapshots", "check", False, True),
    ("default_mark_unread", "Create bookmarks as unread by default", "check", False, True),
    ("default_mark_shared", "Create bookmarks as shared by default", "check", False, True),
    ("custom_css", "Custom CSS", "text", "", "body { color: red; }"),
]
NEEDS_SHARING = {"enable_public_sharing", "default_mark_shared"}
SELECT_OPTIONS = {
    "theme": ["Auto", "Light", "Dark"],
    "bookmark_date_display": ["Relative", "Absolute", "Hidden"],
    "bookmark_description_display": ["Inline", "Separate"],
    "bookmark_link_target": ["New page", "Same page"],
    "tag_search": ["Strict", "Lax"],
    "tag_grouping": ["Alphabetical", "Disabled"],
    "web_archive_integration": ["Disabled", "Enabled"],
}
UPDATED = "Profile updated"
FAILED = "Profile update failed, check the form below for errors"


def control(page, name):
    return page.locator(f"#id_{name}")


def open_settings(page):
    page.goto(PAGE)
    page.get_by_role("heading", name="Settings", level=1).wait_for()
    control(page, "theme").wait_for()


def save(page):
    page.get_by_role("button", name="Save").first.click()
    page.wait_for_load_state("networkidle")


def set_value(page, name, kind, value):
    box = control(page, name)
    if kind == "select":
        box.select_option(label=value)
    elif kind == "check":
        box.set_checked(value)
    else:
        if not box.is_visible():  # the two text areas sit in a section that is shut while they are empty
            box.locator("xpath=ancestor::details").evaluate("e => { e.open = true; }")
        box.fill(value)


def value_of(page, name, kind):
    box = control(page, name)
    if kind == "select":
        return box.evaluate("e => e.selectedOptions[0].innerText.trim()")
    if kind == "check":
        return box.is_checked()
    return box.input_value()


def put_back(page):
    """Sets every control to its default straight in the page (a hidden or disabled one cannot be reached by hand) and saves."""
    open_settings(page)
    for name, _, kind, default, _ in SETTINGS:
        if kind == "select":
            page.evaluate("([n, label]) => { const e = document.getElementById('id_' + n); e.value = [...e.options].find(o => o.text.trim() == label).value; }", [name, default])
        elif kind == "check":
            page.evaluate("([n, v]) => { document.getElementById('id_' + n).checked = v; }", [name, default])
        else:
            page.evaluate("([n, v]) => { document.getElementById('id_' + n).value = v; }", [name, default])
    page.evaluate("() => document.querySelectorAll('input:disabled').forEach(e => { e.disabled = false; e.checked = false; })")
    for name in ("enable_sharing", "enable_public_sharing", "default_mark_shared"):
        page.evaluate("n => { document.getElementById('id_' + n).checked = false; }", name)
    save(page)


@pytest.fixture
def settings(settings_page):
    put_back(settings_page)
    open_settings(settings_page)
    yield settings_page
    put_back(settings_page)


def test_the_page_holds_every_setting_with_its_label_and_default(settings):
    for name, label, kind, default, _ in SETTINGS:
        box = control(settings, name)
        assert box.count() == 1, name
        if label:
            assert box.evaluate("e => e.labels[0].textContent.trim()") == label
        assert value_of(settings, name, kind) == default, name
    for name, options in SELECT_OPTIONS.items():
        assert control(settings, name).locator("option").all_inner_texts() == options


@pytest.mark.parametrize("name,label,kind,default,changed", SETTINGS, ids=[s[0] for s in SETTINGS])
def test_a_saved_setting_is_there_when_the_page_is_opened_again(settings, name, label, kind, default, changed):
    if name in NEEDS_SHARING:
        set_value(settings, "enable_sharing", "check", True)
    if name == "bookmark_description_max_lines":
        set_value(settings, "bookmark_description_display", "select", "Separate")
    set_value(settings, name, kind, changed)
    save(settings)
    assert settings.get_by_text(UPDATED).count() == 1
    open_settings(settings)
    assert value_of(settings, name, kind) == changed
    others = [s for s in SETTINGS if s[0] not in (name, "enable_sharing", "bookmark_description_display") and s[0] not in NEEDS_SHARING]
    for other, _, other_kind, other_default, _ in others:
        assert value_of(settings, other, other_kind) == other_default, f"{other} changed with {name}"


def test_saving_without_a_change_says_the_profile_was_updated(settings):
    save(settings)
    assert settings.get_by_text(UPDATED).count() == 1
    assert settings.get_by_text(FAILED).count() == 0


def test_a_number_of_items_below_ten_is_refused_and_nothing_is_kept(settings):
    set_value(settings, "theme", "select", "Dark")
    set_value(settings, "items_per_page", "number", "5")
    save(settings)
    assert settings.get_by_text(FAILED).count() == 1
    assert settings.get_by_text(UPDATED).count() == 0
    assert value_of(settings, "items_per_page", "number") == "5"
    open_settings(settings)
    assert value_of(settings, "items_per_page", "number") == "30"
    assert value_of(settings, "theme", "select") == "Auto"


def test_a_number_of_items_of_ten_is_kept(settings):
    set_value(settings, "items_per_page", "number", "10")
    save(settings)
    assert settings.get_by_text(UPDATED).count() == 1
    open_settings(settings)
    assert value_of(settings, "items_per_page", "number") == "10"


def test_the_two_sharing_options_wait_for_sharing(settings):
    for name in NEEDS_SHARING:
        assert control(settings, name).is_disabled()
    set_value(settings, "enable_sharing", "check", True)
    for name in NEEDS_SHARING:
        assert control(settings, name).is_enabled()
    set_value(settings, "enable_sharing", "check", False)
    for name in NEEDS_SHARING:
        assert control(settings, name).is_disabled()


def test_the_description_lines_show_only_for_separate_descriptions(settings):
    assert not control(settings, "bookmark_description_max_lines").is_visible()
    set_value(settings, "bookmark_description_display", "select", "Separate")
    assert control(settings, "bookmark_description_max_lines").is_visible()


def test_the_api_profile_shows_the_settings_it_knows(settings, settings_api):
    set_value(settings, "enable_sharing", "check", True)
    set_value(settings, "enable_public_sharing", "check", True)
    for name, kind, value in (
        ("theme", "select", "Dark"),
        ("bookmark_date_display", "select", "Hidden"),
        ("bookmark_link_target", "select", "Same page"),
        ("web_archive_integration", "select", "Enabled"),
        ("tag_search", "select", "Lax"),
        ("display_url", "check", True),
        ("permanent_notes", "check", True),
        ("enable_favicons", "check", True),
    ):
        set_value(settings, name, kind, value)
    save(settings)
    profile = settings_api.get("/user/profile/").json()
    assert {k: profile[k] for k in profile if k not in ("version", "search_preferences")} == {
        "theme": "dark",
        "bookmark_date_display": "hidden",
        "bookmark_link_target": "_self",
        "web_archive_integration": "enabled",
        "tag_search": "lax",
        "enable_sharing": True,
        "enable_public_sharing": True,
        "enable_favicons": True,
        "display_url": True,
        "permanent_notes": True,
    }


def test_the_add_form_starts_unread_when_the_setting_says_so(settings):
    settings.goto(f"{BASE_URL}/bookmarks/new")
    assert not settings.get_by_label("Mark as unread").is_checked()
    open_settings(settings)
    set_value(settings, "default_mark_unread", "check", True)
    save(settings)
    settings.goto(f"{BASE_URL}/bookmarks/new")
    assert settings.get_by_label("Mark as unread").is_checked()


def test_the_add_form_offers_sharing_only_with_sharing_on_and_starts_shared_when_the_setting_says_so(settings):
    settings.goto(f"{BASE_URL}/bookmarks/new")
    assert settings.get_by_label("Share", exact=True).count() == 0
    open_settings(settings)
    set_value(settings, "enable_sharing", "check", True)
    save(settings)
    settings.goto(f"{BASE_URL}/bookmarks/new")
    assert not settings.get_by_label("Share", exact=True).is_checked()
    open_settings(settings)
    set_value(settings, "default_mark_shared", "check", True)
    save(settings)
    settings.goto(f"{BASE_URL}/bookmarks/new")
    assert settings.get_by_label("Share", exact=True).is_checked()


def test_the_list_has_as_many_items_a_page_as_the_setting_says(settings, settings_api, unique):
    made = []
    for i in range(12):
        made.append(settings_api.post("/bookmarks/", params={"disable_scraping": "", "disable_html_snapshot": ""}, json={"url": f"https://example.com/{unique}/{i}", "title": f"item {i:02d}", "tag_names": [unique]}).json()["id"])
    try:
        settings.goto(f"{BASE_URL}/bookmarks?q=%23{unique}")
        assert len(items_of(settings)) == 12
        open_settings(settings)
        set_value(settings, "items_per_page", "number", "10")
        save(settings)
        settings.goto(f"{BASE_URL}/bookmarks?q=%23{unique}")
        assert [r[0] for r in items_of(settings)] == [f"item {i:02d}" for i in range(11, 1, -1)]
        settings.get_by_role("link", name="Next").click()
        settings.wait_for_url("**page=2*")
        assert [r[0] for r in items_of(settings)] == ["item 01", "item 00"]
    finally:
        for bookmark_id in made:
            settings_api.delete(f"/bookmarks/{bookmark_id}/")
