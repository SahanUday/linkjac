---
id: GAP-068
title: ByError carries only a message, with no status or kind to tell why a model call failed
kind: limitation
severity: minor
status: worked-around
area: llm
milestone: M7
found: 2026-12-01
neojac: 0.4.0
command: neojac check
code: E1030
---

## Symptom
A `by llm()` call that fails raises `ByError` with a message and nothing else found to read. A refused key (401), a rate limit (429), an unreachable address and a reply that does not fit the result type differ only in the words of that message.

## Repro
`probe.jac`, in a project with `archwire = false`:

```jac
"""Spike: is there a status or kind on ByError?"""

import from stdjac { ByError }

def show(e: ByError) {
    print(e.status);
    print(e.kind);
    print(e.reason);
    print(e.code);
}
```

```sh
neojac --version    # neojac 0.4.0
neojac check probe.jac
# error[E1030]: ByError has no field 'status' (and the same for 'kind', 'reason', 'code')
```

Then a program that catches `ByError` around a `by llm()` call and prints `e` and `e.args`, run with `ANTHROPIC_API_KEY` set to a made-up value and `JAC_LLM_ADDRESS` at a local stand-in (`parity/model_stand_in.py`) answering 401, 429 or text that is no JSON, and with nothing listening. `e.args` held one string each time:

```text
the model's API answered 401: {"type": "error", "error": {"type": "api_error", "message": "the stand-in refuses"}}
the model's API answered 429: {"type": "error", "error": {"type": "api_error", "message": "the stand-in refuses"}}
tags: the model's reply doesn't fit its result (Expecting value: line 1 column 1 (char 0)): not json
the model's API can't be reached: <urlopen error [Errno 111] Connection refused>
```

## Expected
A way to tell the causes apart without reading prose (a status, a kind, or subclasses), so a program can say "try again later" for a rate limit and "tell the server's owner" for a refused key. `neojac docs language/by-and-sem` says when `ByError` is raised (cannot be reached, answers with an error, every model declines, the reply does not fit) and calls it "The exception an answerer raises when it cannot produce the result"; no page found by `neojac docs search "ByError"` names a field of it. Only the four names above were probed.

## Workaround
The app gives the page one answer for every cause and prints the message to the server's log (`app/impl/tag_suggestions.impl.jac`). `tools/try_suggestions.sh` sorts failures into classes by matching the message's words, which a change of wording would break.

## Cause
Unknown.

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. neojac check: ByError has no field status, kind, reason or code (E1030 four times); language/by-and-sem names no field. The run against a stand-in model was not repeated
