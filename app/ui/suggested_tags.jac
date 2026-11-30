"""Suggested tags: a button that asks for tags for the page on the form, and the tags offered, each added by its own button."""

"""The button and what came of it, or nothing when the server offers no suggestions; `on_pick(name)` puts a tag into the form."""
def:pub SuggestedTags(
    url: str, title: str, description: str, tag_string: str, on_pick: any
) -> JsxElement;
