obj TagRow {
    has id: int = 0,
        name: str = "",
        count: int = 0;
}

obj TagTable {
    has rows: list[TagRow] = [],
        total: int = 0;
}

def:prot tag_table(search: str, sort: str, unused: bool) -> TagTable;
def:prot tag_name(tag_id: int) -> str;
def:prot save_tag(tag_id: int, name: str) -> str;
def:prot remove_tag(tag_id: int);
def sorted_rows(rows: list[TagRow], sort: str) -> list[TagRow];
def row_name_key(row: TagRow) -> str;
def row_count_key(row: TagRow) -> int;
