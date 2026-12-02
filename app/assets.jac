import os;
import from stdjac { remove }
def snapshots_enabled -> bool;
def ask_for_snapshot(owner: Root, bookmark: Bookmark);
def request_snapshot(owner: Root, bookmark: Bookmark);
def assets_of(bookmark: Bookmark) -> list[Asset];
def find_asset(bookmark: Bookmark, asset_id: int) -> Asset | None;
def complete_snapshot(asset: Asset, bookmark: Bookmark, text: str);
def delete_asset(asset: Asset);
def fail_snapshot(asset: Asset);
