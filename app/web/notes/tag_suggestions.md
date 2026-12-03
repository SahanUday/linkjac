# tag_suggestions

Tag suggestions: tags a language model proposes for the page on the form, offered to the user and never saved by themselves.

Tests of what is offered from a model's answer, and of what is said when the model is not asked.

## Suggestions

What the form is told: the tags offered, or why there are none.

## propose_tags

The model's own answer to one page: tag names as it writes them.

## offered_names

The names from `proposed` that can be offered: written as tag names are, each once, in the user's spelling where they have the tag, without those already typed, five at most.

A line break or a tab would split the name in the field it is put into.

## suggestions_offered

Off unless the server's owner turns it on: a suggestion sends the address, the texts and the user's tag names to the model's provider.

Whether this server offers suggestions: LINKJAC_TAG_SUGGESTIONS says so.

## suggest_tags

Tags for the page the form describes, for the caller to take or leave; `tag_string` is what the Tags field holds.

The detail names the provider's reply, which is for the server's owner, not the page.
WORKAROUND(GAP-068): ByError says why only in its message, so every cause gets one answer.

## asked

Runs `suggest_tags` with the setting as given and no key, so no test reaches a model.

## test an answer is offered as tag names, each once, in the user's spelling, without those typed

The typed name comes early: past the fifth place the limit would hide it anyway.
