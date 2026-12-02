# Lint conversion, tried on a copy

2026-12-01, neojac 0.5.7, on a clone of commit `e6f8d6a` at `~/.claude-scratch/linkjac/bump-0.5.7/convert`. **The real tree is not converted.**

Done in the copy: `[check.lint] ignore` replaced by `[fmt] notes = true` in the 5 `jac.toml`, then `neojac fmt --fix .` in each of the 5 projects (all exit 0).

| Compared | Before | Copy |
|---|---|---|
| `WORKAROUND` markers counted | 69 in 33 gaps | **62 in 30 gaps** |
| Module descriptions (`gaps.py map`) | 51 lines | identical |
| `gaps.py check` | 0 errors | 3 errors (GAP-030, GAP-031, GAP-068 have no counted marker), 2 warnings |
| Comment and docstring lines found in a notes file | 354 | 353; the other is JSX text that stayed in the code |

## What was lost

No marker's text was lost. `fmt --fix` writes adjacent comment lines as one paragraph, and `gaps.py` counts a marker only where it starts a paragraph, so these 7 stopped counting:

| Gap | Notes file | Behind |
|---|---|---|
| GAP-030, GAP-031, GAP-032, GAP-033 | `plugins/rest_bridge/notes/bridge.md`, `## RestBridge` | the GAP-037 marker |
| GAP-060 or GAP-032 (one of the two) | `app/notes/rest.md` | the other marker of the pair |
| GAP-059 | `plugins/linkauth/notes/keyring.md`, `## LinkAuth.caller` | an ordinary comment |
| GAP-068 | `app/notes/tag_suggestions.md` | an ordinary comment |

## Proposed fix, tried on a second copy

In `convert-fixed`: after `fmt --fix`, a blank line before each of the 7 markers. Result: 69 markers in 33 gaps, `check` 0 errors and 0 warnings, map identical.

The conversion also re-wraps long strings (59 added lines in `.jac` files). No test or parity run has seen the converted tree.
