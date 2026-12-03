glob __all__: list[str] = ["epoch_of", "delete_bookmark", "export_netscape"];

obj ImportResult {
    has total: int = 0,
        success: int = 0,
        failed: int = 0;
}

def make_missing_tags(owner: Root, listed: list[NetscapeBookmark]);
def is_refused(listed: NetscapeBookmark) -> bool;
def add_tags(owner: Root, bookmark: Bookmark, names: list[str]);
def save_listed(owner: Root, listed: NetscapeBookmark, map_private_flag: bool);
def import_netscape(owner: Root, text: str, map_private_flag: bool = False) -> ImportResult;
