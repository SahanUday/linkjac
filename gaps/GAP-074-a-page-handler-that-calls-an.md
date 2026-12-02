---
id: GAP-074
title: A page handler that calls an async function through a value typed any runs nothing, and check and build say nothing
kind: regression
severity: major
status: worked-around
area: compiler
milestone: M8
found: 2026-12-01
neojac: 0.5.7
fixed-in:
introduced-in: 0.5.7
command:
code:
---

## Symptom
A component calls an `async def` it was given as a prop typed `any`, as a statement in a handler: `onClick={lambda { on_go(); }}`. A click does nothing: the function's body never runs, the browser reports no error, and `neojac check` and `neojac build` are clean. In the port the Archive and Unarchive buttons stopped working (parity 211/214), though the same code passed on 0.4.0 (parity 213/214, `bump/0.4.0-0.5.7/baseline.md`).

Only the parity suite caught it: `neojac check`, `neojac build` and all 79 `neojac test` tests (none runs a page) were clean, and the first parity run of the port failed two browser checks (`test_archiving_moves_the_bookmark_to_the_archived_list` and `test_unarchiving_moves_the_bookmark_back`).

## Repro
A browser space with React (`index.html`, `vite.config.ts` and the `[npm."eco/web"]` table as in `app/`) and this `pages/index.jac`, its bodies moved to `impl/` by `neojac fmt --fix`:

```jac
def Go(on_go: any) -> JsxElement {
    return <button onClick={lambda { on_go(); }}>go</button>;
}

def:pub page -> JsxPage {
    has said: str = "waiting";

    async def go {
        said = "ran";
    }

    return <div><p>{said}</p><Go on_go={go} /></div>;
}
```

```sh
neojac --version                      # neojac 0.5.7
neojac check && neojac build api      # clean
# serve dist/api-linux-x86_64/api, open / and click "go": the paragraph still reads "waiting"
# with on_go: Callable[[], Coroutine[any, any, None]] in place of any, neojac check: error E1278
```

## Expected
The call refused or run. `neojac docs E1278` says a statement that calls an `async def` and drops the result is an error, and it is one where the type is known; `neojac docs language/async` says calling an `async def` runs none of its body. With `any` nothing says so, at build or at run time.

## Workaround
The prop is typed `Callable[[int, bool], Coroutine[any, any, None]]` and the lambda ends without `;`, so its value is the coroutine, which the caller runs (`WORKAROUND(GAP-074)` in `app/ui/notes/bookmark_list.md`).

## Cause
Guess: the call is only found to make a coroutine where its type says so, and 0.4.0's output ran it as a promise.

<!-- ## Rechecks: made by `python3 tools/gaps.py recheck`, one line each. `fixed-in` is set by it; `introduced-in` is for kind regression. -->

## Rechecks
- 2026-12-01 neojac 0.5.7: still-open. repro run when logged: after a click the paragraph reads 'waiting', no browser error; typed as Callable returning Coroutine, check reports E1278
