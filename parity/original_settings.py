"""The original's own development settings, with every file it writes moved under PARITY_DATA, so each run starts from nothing."""

import os

from bookmarks.settings.dev import *  # noqa: F403

_data = os.environ["PARITY_DATA"]

DATABASES["default"]["NAME"] = os.path.join(_data, "db.sqlite3")  # noqa: F405
HUEY["filename"] = os.path.join(_data, "tasks.sqlite3")  # noqa: F405
LD_FAVICON_FOLDER = os.path.join(_data, "favicons")
LD_PREVIEW_FOLDER = os.path.join(_data, "previews")
LD_ASSET_FOLDER = os.path.join(_data, "assets")
# The development server answers /static/ from these folders, the downloaded favicons among them.
STATICFILES_DIRS = [os.path.join(BASE_DIR, "bookmarks", "styles"), LD_FAVICON_FOLDER, LD_PREVIEW_FOLDER]  # noqa: F405
