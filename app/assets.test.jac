def seed(url: str) -> Bookmark {
    return root ++> Bookmark(
        id=next_asset_id(root),
        url=url,
        url_normalized=url,
        date_added=now_utc(),
        date_modified=now_utc(),
    );
}

test "no snapshot is asked for while the server does not make them" {
    made = seed("https://assets.example/off");
    ask_for_snapshot(root, made);
    assert assets_of(made) == [];
}

test "a pending asset is found by its id under its bookmark" {
    made = seed("https://assets.example/done");
    asset = made +>:HasAsset:+> Asset(id=next_asset_id(root), date_created=now_utc());
    assert asset.status == "pending" and asset.file is None;
    assert find_asset(made, asset.id) is asset and find_asset(made, asset.id + 1) is None;
}

test "an asset that failed says so, and deleting the bookmark removes its assets" {
    made = seed("https://assets.example/failed");
    asset = made +>:HasAsset:+> Asset(id=next_asset_id(root), date_created=now_utc());
    fail_snapshot(asset);
    assert asset.status == "failure";
    delete_asset(asset);
    assert assets_of(made) == [];
}
