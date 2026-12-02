"""Where a removed snapshot's bytes go: the original deletes the file when the asset is removed; the port keeps it until a sweep.

PARITY_ASSET_DIR is the folder the app keeps page bytes in (the original's assets folder, the port's files folder).
On the port, PARITY_FILES_DB names the files plugin's database; the check makes every kept file two hours older there, because a sweep takes only a file left for an hour.
"""

import os
import sqlite3
from pathlib import Path

from conftest import FIXTURE, eventually, finished_asset

ASSET_DIR = Path(os.environ.get("PARITY_ASSET_DIR", "/nonexistent"))
FILES_DB = os.environ.get("PARITY_FILES_DB", "")
SOME = 1000  # the original compresses a snapshot, so a 4.8 MB page of one repeated line is a few kilobytes on its disk


def bytes_kept():
    """The bytes of every file under the asset folder, apart from the files plugin's own database."""
    return sum(f.stat().st_size for f in ASSET_DIR.rglob("*") if f.is_file() and not f.name.startswith("files.db"))


def age_kept_files():
    if FILES_DB:
        with sqlite3.connect(FILES_DB, timeout=30) as db:
            db.execute("update files set made = made - 7200")


def make_and_finish(jobs_api, unique):
    response = jobs_api.post("/bookmarks/", params={"disable_scraping": ""}, json={"url": f"{FIXTURE}/big?{unique}"})
    assert response.status_code == 201, response.text
    return response.json(), finished_asset(jobs_api, response.json()["id"])


def test_a_snapshot_is_kept_as_bytes_in_the_asset_folder(jobs_api, unique):
    assert ASSET_DIR.is_dir(), "PARITY_ASSET_DIR is not a folder"
    before = bytes_kept()
    made, done = make_and_finish(jobs_api, unique)
    assert done["status"] == "complete"
    assert bytes_kept() - before > SOME


def test_removing_an_asset_frees_its_bytes(jobs_api, unique):
    before = bytes_kept()
    made, done = make_and_finish(jobs_api, unique)
    assert bytes_kept() - before > SOME
    assert jobs_api.delete(f"/bookmarks/{made['id']}/assets/{done['id']}/").status_code == 204
    age_kept_files()
    assert eventually(lambda: bytes_kept() <= before, 30), f"{bytes_kept() - before} bytes of the removed snapshot are still kept"


def test_removing_the_bookmark_frees_the_bytes_of_its_snapshot(jobs_api, unique):
    before = bytes_kept()
    made, done = make_and_finish(jobs_api, unique)
    assert bytes_kept() - before > SOME
    assert jobs_api.delete(f"/bookmarks/{made['id']}/").status_code == 204
    age_kept_files()
    assert eventually(lambda: bytes_kept() <= before, 30), f"{bytes_kept() - before} bytes of the removed bookmark's snapshot are still kept"
