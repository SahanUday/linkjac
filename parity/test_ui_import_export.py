"""The import and export form of the settings page: choosing a file, what it says after, the option that shares public bookmarks, and the download."""

import re

import pytest

from conftest import BASE_URL
from test_ui_settings import open_settings, settings  # noqa: F401 (settings is a fixture)


def file_of(*rows):
    return ("<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<TITLE>Bookmarks</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n" + "\n".join(rows) + "\n</DL><p>\n").encode()


def row(url, title, attrs=""):
    return f'<DT><A HREF="{url}" {attrs}>{title}</A>'


def upload(page, content, shared=False):
    """Opens the settings page, chooses a file with `content` (bytes), and presses the import button; None chooses no file."""
    open_settings(page)
    if content is not None:
        page.locator("input[type=file]").set_input_files(files=[{"name": "bookmarks.html", "mimeType": "text/html", "buffer": content}])
    if shared:
        page.get_by_label("Import public bookmarks as shared").check()
    page.get_by_role("button", name="Upload").click()
    page.wait_for_load_state("networkidle")


@pytest.fixture
def imported(settings_api, unique):
    """The bookmarks of this check, found by their tag, and removed when it ends."""
    tag = f"{unique}-ie"

    def found():
        rows = settings_api.get("/bookmarks/", params={"q": f"#{tag}", "limit": 100}).json()["results"]
        return {r["title"]: r for r in rows}

    yield tag, found
    for r in found().values():
        settings_api.delete(f"/bookmarks/{r['id']}/")


def test_the_form_has_a_file_field_an_option_and_an_upload_button(settings):
    assert settings.locator("input[type=file]").count() == 1
    assert settings.get_by_label("Import public bookmarks as shared").is_checked() is False
    assert settings.get_by_role("button", name="Upload").count() == 1
    assert settings.get_by_text("Import bookmarks and tags in the Netscape HTML format. This will execute a sync where new bookmarks are added and existing ones are updated.").count() == 1
    assert settings.get_by_text("Export all bookmarks in Netscape HTML format.").count() == 1
    assert settings.get_by_role("link", name="Download (.html)").count() == 1


def test_a_file_is_imported_and_the_page_says_how_many(settings, imported, unique):
    tag, found = imported
    upload(settings, file_of(row(f"https://example.com/{unique}/a", "First", f'ADD_DATE="1700000000" TAGS="{tag},extra"'), row(f"https://example.com/{unique}/b", "Second", f'TAGS="{tag}"')))
    assert settings.get_by_text("2 bookmarks were successfully imported.").count() == 1
    rows = found()
    assert sorted(rows) == ["First", "Second"]
    assert sorted(rows["First"]["tag_names"]) == sorted([tag, "extra"])


def test_a_bookmark_that_exists_is_updated_and_counted(settings, imported, unique):
    tag, found = imported
    content = file_of(row(f"https://example.com/{unique}/a", "Again", f'TAGS="{tag}"'))
    upload(settings, content)
    upload(settings, content)
    assert settings.get_by_text("1 bookmarks were successfully imported.").count() == 1
    assert list(found()) == ["Again"]


def test_bookmarks_are_private_unless_the_option_maps_public_ones_to_shared(settings, imported, unique):
    tag, found = imported
    content = file_of(row(f"https://example.com/{unique}/pub", "Public", f'TAGS="{tag}" PRIVATE="0"'), row(f"https://example.com/{unique}/priv", "Private", f'TAGS="{tag}" PRIVATE="1"'))
    upload(settings, content)
    assert {t: r["shared"] for t, r in found().items()} == {"Public": False, "Private": False}
    upload(settings, content, shared=True)
    assert {t: r["shared"] for t, r in found().items()} == {"Public": True, "Private": False}


def test_no_file_chosen_asks_for_one(settings):
    upload(settings, None)
    assert settings.get_by_text("Please select a file to import.").count() == 1


def test_a_text_that_is_not_a_bookmark_file_imports_nothing(settings):
    upload(settings, b"this is not a bookmark file")
    assert settings.get_by_text("0 bookmarks were successfully imported.").count() == 1


def test_bytes_that_are_not_text_give_the_error_message(settings):
    upload(settings, b"\xff\xfe\x00\x80 not utf-8 \xc3\x28")
    assert settings.get_by_text("An error occurred during bookmark import.").count() == 1


def test_the_download_is_a_netscape_file_of_the_account_named_by_the_time(settings, imported, unique):
    tag, found = imported
    upload(settings, file_of(row(f"https://example.com/{unique}/x", "Exported one", f'ADD_DATE="1700000000" TAGS="{tag}"')))
    open_settings(settings)
    with settings.expect_download() as download:
        settings.get_by_role("link", name="Download (.html)").click()
    got = download.value
    assert re.fullmatch(r"bookmarks_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.html", got.suggested_filename)
    text = open(got.path(), encoding="utf-8").read()
    assert text.startswith("<!DOCTYPE NETSCAPE-Bookmark-file-1>")
    assert f'HREF="https://example.com/{unique}/x"' in text and "Exported one" in text and f'TAGS="{tag}"' in text
