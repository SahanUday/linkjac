"""Text sweep: every page of the target, loaded with the same data, has the same visible text as the original's."""

import difflib
import os
import re
from pathlib import Path

import pytest

from conftest import BASE_URL, QUIET, wipe_account
from ui import TARGET, sign_in

SNAPSHOTS = Path(__file__).parent / "text"
RECORD = os.environ.get("PARITY_RECORD_TEXT") == "1"

BOOKMARKS = [
    ("Alpha page", ["red", "blue"], {"description": "First one", "notes": "a note"}),
    ("Beta page", ["blue"], {"unread": True}),
    ("Gamma page", [], {}),
    ("Delta archived", ["green"], {"is_archived": True}),
]
PAGES = {
    "list": "/bookmarks",
    "archived": "/bookmarks/archived",
    "new": "/bookmarks/new",
    "edit": "/bookmarks/{first}/edit",
    "tags": "/tags",
    "tag_new": "/tags/new",
    "search": "/bookmarks?q=%23blue",
    "empty": "/bookmarks?q=zzzz",
    "preferences": "/bookmarks",
    "settings": "/settings/general",
    "bulk": "/bookmarks",
    "bulk_selected": "/bookmarks",
    "bulk_archived": "/bookmarks/archived",
}
# A page that is read with something opened first: the button (by its accessible name) that is pressed after the page has loaded.
def open_preferences(page):
    page.get_by_role("button", name="Search preferences").click()
    page.get_by_role("button", name="Apply").wait_for()


def open_bulk_bar(page):
    page.get_by_role("button", name="Bulk edit").click()
    page.locator("button[name=bulk_execute]").wait_for()


def select_everything_to_tag(page):
    """The bar open, Add tags chosen and every item checked: the tag field and the box for every bookmark of the search show."""
    open_bulk_bar(page)
    page.locator("select[name=bulk_action]").select_option(label="Add tags")
    page.locator(".bulk-edit-bar").get_by_role("checkbox").first.set_checked(True, force=True)
    page.get_by_role("checkbox", name=re.compile(r"All \d+ bookmarks")).wait_for()


OPENED_BY = {"preferences": open_preferences, "bulk": open_bulk_bar, "bulk_selected": select_everything_to_tag, "bulk_archived": open_bulk_bar}

# What a user reads in a form control: its label (or placeholder) and its value, the selected option for a menu.
READ_FIELDS = """() => [...document.querySelectorAll('input,textarea,select')]
  .filter(e => e.type !== 'hidden' && e.type !== 'submit' && e.offsetParent !== null)
  .map(e => (e.getAttribute('aria-label') || (e.getAttribute('aria-labelledby') && document.getElementById(e.getAttribute('aria-labelledby')).innerText) || (e.labels && e.labels[0] ? e.labels[0].textContent.trim() : '') || e.placeholder || e.name)
    + ' = ' + (e.type === 'checkbox' ? e.checked : e.tagName === 'SELECT' ? e.selectedOptions[0].text : e.value))"""
# The words of the page in document order, from its text nodes, so that CSS (which decides where innerText breaks lines) cannot change them.
READ_TEXT = """() => {
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, parent = node.parentElement;
    if (node.textContent.trim() && parent.checkVisibility() && !['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEXTAREA'].includes(parent.tagName)) out.push(node.textContent.trim());
  }
  return out.join(' ');
}"""
# A submit button's caption is its value, which innerText leaves out.
SHOW_SUBMITS = "document.querySelectorAll('input[type=submit]').forEach(e => e.after(' ' + e.value + ' '))"

# Where the port still differs from the original on a page: (words the original has, words the port has), in page order.
# Each kind is a line of "M4 web UI" in Known deviations in PLAN.md. A difference that goes away, or a new one, fails the check.
BRAND = ("LINKDING", "")  # the original's heading text; the port has no brand
MENU = ("", "Archived Tags")  # the original's Bookmarks menu holds Archived and Tags; the port shows them in the bar
DATE_VIEW = ("<date> | View", "")  # the date link and the View link of each bookmark (no details page, no date shown)
UNREAD_BAR = ("|", "")  # the bar before the unread mark of a bookmark (the mark itself is the same)
PREFERENCES_BUTTON = ("", "Preferences")  # the original's button for the search preferences is an icon with a label for a screen reader; the port's has the word
CHANGE_PASSWORD = ('Change password', '')  # no password page: accounts belong to the auth plugin
LINK_STOP_ARCHIVE = ('Machine .', 'Machine.')  # the original's help text has a link before the full stop, a text node of its own; the port's is one text
LINK_STOP_SHARED = ('page .', 'page.')  # same: a link before the full stop
SNAPSHOT_BUTTON = ('Create missing HTML snapshots', '')  # the button that makes the missing snapshots is not ported
GLOBAL_SETTINGS = ('Global settings Landing page The page that unauthenticated users are redirected to when accessing the root URL. Guest user profile The user profile to use for users that are not logged in. This will affect how publicly shared bookmarks are displayed regarding theme, bookmark list settings, etc. You can either use your own profile or create a dedicated user for this purpose. By default, a standard profile with fixed settings is used. Enable prefetching links on hover Prefetches internal links when hovering over them. This can improve the perceived performance when navigating application, but also increases the load on the server as well as bandwidth usage. Save', '')  # the global settings section, for superusers; not ported
LATEST = ('(latest)', '')  # the original asks whether it runs the latest version; the port is not linkding
LANDING_FIELD = ('Landing page', '')  # the global settings are not ported (superusers only in the original: no landing page choice, guest profile or prefetching)
GLOBAL_FIELDS = ('Login | Guest user profile = Standard profile | Enable prefetching links on hover = false', '')  # the global settings fields, not ported
FILE_FIELD = ('| import_file =', '')  # the original's file input is named import_file; the port's has no name
NOTES_TOGGLE = ("| Notes", "")  # the button that shows a bookmark's notes
BUNDLES = ("Bundles", "")  # the bundles region (bundles are not ported)
LETTER = ("b lue r ed", "blue red")  # the tag cloud puts a tag's first letter in an element of its own
TAG_BAR = ("|", "")  # the bar between a bookmark's tags and its description
SELECT_ALL_LABEL = ("", "Select all")  # the original's select-all box has no label; the port names it for a screen reader
ACTION_LABEL = ("bulk_action", "Bulk action")  # the original's action menu is known by its field name; the port's has a label
KNOWN = {
    "list": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, DATE_VIEW, UNREAD_BAR, TAG_BAR, DATE_VIEW, NOTES_TOGGLE, BUNDLES, LETTER],
    "archived": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, BUNDLES, ("g reen", "green")],
    "new": [BRAND, MENU],
    "edit": [BRAND, MENU, ("Refresh from website Clear", ""), ("Clear Notes", "")],
    "tags": [BRAND, MENU, ("Merge Tags", ""), ("Previous 1 Next", "")],
    "search": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, UNREAD_BAR, TAG_BAR, DATE_VIEW, NOTES_TOGGLE, BUNDLES, ("-blue r ed", "blue red")],
    "empty": [BRAND, MENU, PREFERENCES_BUTTON, ("bookmarklet . Bundles", "bookmarklet.")],
    "preferences": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, DATE_VIEW, UNREAD_BAR, TAG_BAR, DATE_VIEW, NOTES_TOGGLE, BUNDLES, LETTER],
    "bulk": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, DATE_VIEW, UNREAD_BAR, TAG_BAR, DATE_VIEW, NOTES_TOGGLE, BUNDLES, LETTER, SELECT_ALL_LABEL, ACTION_LABEL],
    "bulk_selected": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, DATE_VIEW, UNREAD_BAR, TAG_BAR, DATE_VIEW, NOTES_TOGGLE, BUNDLES, LETTER, SELECT_ALL_LABEL, ACTION_LABEL],
    "bulk_archived": [BRAND, MENU, PREFERENCES_BUTTON, DATE_VIEW, BUNDLES, ("g reen", "green"), SELECT_ALL_LABEL, ACTION_LABEL],
    "settings": [BRAND, MENU, CHANGE_PASSWORD, LINK_STOP_ARCHIVE, LINK_STOP_SHARED, SNAPSHOT_BUTTON, GLOBAL_SETTINGS, LATEST, LANDING_FIELD, GLOBAL_FIELDS, FILE_FIELD],
}


def normalised(text):
    """Whitespace collapsed to single spaces, the relative dates ("Today", "3 days ago") made one word, a tag's # dropped."""
    text = " ".join(text.split())
    text = re.sub(r"\b(Today|Yesterday|\d+ (?:day|week|month|year)s? ago)\b", "<date>", text)
    return re.sub(r"(^| )#(?=\w)", r"\1", text)  # linkding draws the # of a tag link in CSS (::before), so its text has none


def differences(original, port):
    """The runs of words that differ, as (original's words, port's words)."""
    a, b = original.split(" "), port.split(" ")
    found = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return [(" ".join(a[i1:i2]), " ".join(b[j1:j2])) for tag, i1, i2, j1, j2 in found if tag != "equal"]


@pytest.fixture(scope="module")
def page_texts(api, browser):
    """The visible text of each page, read once with the account holding exactly the data above."""
    wipe_account(api)
    ids = []
    for number, (title, tags, more) in enumerate(BOOKMARKS):
        body = {"url": f"https://example.com/{number}", "title": title, "tag_names": tags, **more}
        response = api.post("/bookmarks/", params=QUIET, json=body)
        assert response.status_code == 201, response.text
        ids.append(response.json()["id"])
    assert api.post("/tags/", json={"name": "unused"}).status_code == 201
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(10000)
    try:
        sign_in(page)
        texts = {}
        for name, address in PAGES.items():
            page.goto(BASE_URL + address.format(first=ids[0]))
            page.wait_for_load_state("networkidle")
            if name in OPENED_BY:
                OPENED_BY[name](page)
            page.evaluate(SHOW_SUBMITS)
            texts[name] = normalised(page.evaluate(READ_TEXT) + " [fields] " + " | ".join(page.evaluate(READ_FIELDS)))
    finally:
        context.close()
        wipe_account(api)
    return texts


@pytest.mark.parametrize("name", PAGES)
def test_the_visible_text_of_a_page_matches_the_original(page_texts, name):
    snapshot = SNAPSHOTS / f"{name}.txt"
    if TARGET == "original":
        if RECORD:
            SNAPSHOTS.mkdir(exist_ok=True)
            snapshot.write_text(page_texts[name] + "\n", encoding="utf-8")
        assert page_texts[name] == snapshot.read_text(encoding="utf-8").strip()
    else:
        found = differences(snapshot.read_text(encoding="utf-8").strip(), page_texts[name])
        assert found == KNOWN.get(name, []), "\n".join(map(repr, found))
