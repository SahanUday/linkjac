node IdCounter {
    has last_bookmark: int = 0,
        last_tag: int = 0,
        last_asset: int = 0;
}

def counter_of(owner: Root) -> IdCounter;
def next_bookmark_id(owner: Root) -> int;
def next_tag_id(owner: Root) -> int;
def next_asset_id(owner: Root) -> int;
