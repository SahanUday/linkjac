import from datetime { datetime }

node Tag {
    has id: int,
        name: str,
        date_added: datetime;
}

def tag_id_of(tag: Tag) -> int;
def name_key(name: str) -> str;
def sanitize_tag_name(name: str) -> str;
def parse_tag_string(text: str, delimiter: str = ",") -> list[str];
def find_tag(owner: Root, called: str) -> Tag | None;
def find_tag_by_id(owner: Root, tag_id: int) -> Tag | None;
def list_tags(owner: Root) -> list[Tag];
def delete_tag(tag: Tag);
def rename_tag(owner: Root, tag: Tag, called: str) -> bool;
def find_or_make_tag(owner: Root, called: str) -> Tag;
