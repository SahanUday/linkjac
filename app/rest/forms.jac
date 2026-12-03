import from datetime { datetime }

obj DraftReading {
    has draft: BookmarkDraft,
        errors: dict[str, list[str]] = {};
}

def iso_utc(stamp: datetime) -> str;
def archive_url_of(bookmark: Bookmark) -> str;
def tag_json(tag: Tag) -> dict[str, any];
def profile_json(profile: UserProfile) -> dict[str, any];
def bookmark_json(bookmark: Bookmark, origin: str = "") -> dict[str, any];
def read_draft(given: dict[str, any], start: BookmarkDraft, url_required: bool) -> DraftReading;
