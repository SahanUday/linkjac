glob __all__: list[str] = ["BookmarkDraft", "create_bookmark"];

obj Token {
    has kind: str,
        text: str = "";
}

obj SearchNode {
    has kind: str,
        text: str = "",
        left: SearchNode | None = None,
        right: SearchNode | None = None;
}

obj ExpressionReading {
    has tree: SearchNode | None = None,
        valid: bool = True;
}

def tokenize(query: str) -> list[Token];
def parse_expression(query: str) -> ExpressionReading;
def node_matches(part: SearchNode, bookmark: Bookmark, lax: bool) -> bool;
