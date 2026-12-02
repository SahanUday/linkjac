impl bulk_action_options(archived: bool, sharing: bool, snapshots: bool) -> list[list[str]] {
    options = [
        ["unarchive", "Unarchive"] if archived else ["archive", "Archive"],
        ["delete", "Delete"],
        ["tag", "Add tags"],
        ["untag", "Remove tags"],
        ["read", "Mark as read"],
        ["unread", "Mark as unread"],
    ];
    if sharing {
        options = options + [["share", "Share"], ["unshare", "Unshare"]];
    }
    options = options + [["refresh", "Refresh from website"]];
    if snapshots {
        options = options + [["snapshot", "Create HTML snapshot"]];
    }
    return options;
}

impl BulkEditBar(
    options: list[list[str]],
    action: str,
    tags: str,
    all_checked: bool,
    any_checked: bool,
    across: bool,
    total: int,
    on_action: any,
    on_tags: any,
    on_all: any,
    on_across: any,
    on_execute: any,
) -> JsxElement {
    return <div className="bulk-edit-bar">
        <input
            type="checkbox"
            aria-label="Select all"
            checked={all_checked}
            onChange={lambda (e: any) { on_all(e.target.checked); }}
        />
        <select
            name="bulk_action"
            aria-label="Bulk action"
            value={action}
            onChange={lambda (e: any) { on_action(e.target.value); }}
        >{[<option key={o[0]} value={o[0]}>{o[1]}</option> for o in options]}</select>
        {[
            <input
                key="tags"
                type="text"
                placeholder="Tag names..."
                aria-label="Tag names"
                value={tags}
                onChange={lambda (e: any) { on_tags(e.target.value); }}
            />
            for _ in range(1)
            if action == "tag" or action == "untag"
        ]}
        <button
            type="button"
            name="bulk_execute"
            disabled={not any_checked}
            onClick={lambda { on_execute(); }}
        >Execute</button>
        {[
            <label key="across">
                <input
                    type="checkbox"
                    name="bulk_select_across"
                    checked={across}
                    onChange={lambda (e: any) { on_across(e.target.checked); }}
                />
                {"All "}
                <span className="total">{str(total)}</span>
                {" bookmarks"}
            </label>
            for _ in range(1)
            if all_checked
        ]}
    </div>;
}
