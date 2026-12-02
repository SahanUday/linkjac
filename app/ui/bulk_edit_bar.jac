def:pub BulkEditBar(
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
) -> JsxElement;
def bulk_action_options(archived: bool, sharing: bool, snapshots: bool) -> list[list[str]];
