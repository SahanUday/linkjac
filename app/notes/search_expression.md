# search_expression

Search expression: linkding's search language (and, or, not, quotes, parentheses, #tags, !keywords) read into a tree and tested on a bookmark.

## __all__

WORKAROUND(GAP-028): names wired in for search_expression.test.jac only; E1146 flags them under bare check unless listed here.

## Token

One word of a query: its kind (term, tag, keyword, and, or, not, open, close) and its text.

## SearchNode

One node of the tree a query is read into: a leaf (term, tag, keyword) or and, or, not over its parts.

## ExpressionReading

The tree of a query, None for an empty one, and whether the query could be read at all.

## tokenize

A query cut into tokens the way linkding's tokenizer cuts it.

## parse_expression

A query read into a tree; `valid` is False for one linkding refuses (it then finds nothing).

## node_matches

Whether a bookmark satisfies the tree; with `lax`, a plain term also matches a tag name.

## run_end

Where a run of characters that is not blank and holds none of `stops` ends, from `start`.

## unescaped

The character a backslash and `mark` stand for.

## read_quoted

The text of a quoted string whose opening quote is at `start`, and where it ends; an unclosed one runs to the end.

## operator_kind

The kind of a bare word: and, or and not are operators, anything else is a term.

## Reader

A reader over the tokens of one query, which parse functions move along.

## peek_kind

The kind of the token the reader is at, or "end" past the last one.

## starts_operand

Whether a token of this kind can begin an operand.

## parse_not

Read a not, a parenthesized group or a leaf.

## parse_and

Read operands joined by and, or by nothing at all.

## parse_or

Read and-groups joined by or.

## keyword_holds

Whether a bookmark meets a `!keyword`; an unknown keyword holds for every bookmark.
