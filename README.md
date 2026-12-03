# linkjac

[linkding](https://github.com/sissbruecker/linkding) (a bookmark manager) rebuilt in Jac with neojac, as a dogfooding exercise. The point is the list of what neojac could not do, published at the project's GitHub Pages site.

## Setup (once)

Needs `git`, `curl`, `uv` and Python 3 on Linux or WSL2. linkding's frontend build also needs Node (`fnm install --lts`).

```sh
git clone <this repo> && cd linkjac
bash tools/setup.sh        # installs the neojac release named in NEOJAC_VERSION, clones linkding at the pinned commit
git add -A && git commit -m "Pin linkding"
```

Then enable the site: GitHub, Settings, Pages, Source: GitHub Actions. The repo must be public on a free account.

The project stays on the neojac release named in `NEOJAC_VERSION`. It changes only through the version bump (`tools/bump.py`), on a `bump/` branch.

## Working

Each day: do a slice of the current milestone in `PLAN.md`, log what neojac could not do in `gaps/`, add a short `journal/YYYY-MM-DD.md`, then commit and push. The site updates in about a minute. `python3 tools/gaps.py update` prints the text for the team; `python3 tools/gaps.py check` must pass.

## Layout

| Path | Holds |
|---|---|
| `PLAN.md` | Milestones and status |
| `gaps/` | One file per gap; `_TEMPLATE.md` and `_EXAMPLE.md` show the form |
| `journal/` | One short file per working day |
| `parity/` | Checks that run against the original and the port |
| `app/` | The Jac project, in packages (below) |
| `reference/` | The original app, read-only |
| `arch.svg` | Architecture picture from `neojac arch`, shown on the site |
| `tools/gaps.py` | `new`, `recheck`, `check`, `status`, `update`, `map`, `site`; tests in `tools/test_gaps.py` |
| `tools/bump.py` | Compares the docs of two neojac versions: `doctor`, `snapshot`, `diff`, `impact`, `list`, `selftest` |
| `bump/` | Docs snapshots by version, and one folder per version change |
| `NEOJAC_VERSION` | The neojac release in use |

GitHub's language bar leaves out the test harness (`parity/`) and the Python and shell scripts in `tools/` (via `.gitattributes`): they run the project (gap log, site, version bump, secret scan) and are not the port, so the bar shows the port's own code.

Bytes of source by language (2026-12-03, `.jac` and `.py` files only, no generated or dependency folders):

| Folder | Jac | Python |
|---|---|---|
| `app/` | 198,585 | 0 |
| `plugins/` | 40,704 | 0 |
| `libraries/` | 1,907 | 0 |
| `parity/` | 0 | 202,858 |
| `tools/` | 0 | 93,486 |

The Jac project in `app/` is 60 modules in 11 packages. Each package has its own `impl/`, `notes/` and, where it has tests, `test/`; `archwire.jac` and `notes/archwire.md` are at the top. `neojac arch` draws the layers (`arch.svg`).

| Package | Holds | Layer |
|---|---|---|
| `core/` | clock, ids, urls, tags, bookmarks, profiles, bulk_changes, assets, favicons | domain |
| `search/` | matching, expression, query | domain |
| `netscape/` | parser, exporter, importer | domain |
| `net/` | address_guard, fetch, website | net |
| `jobs/` | background, favicon, snapshot | jobs |
| `rest/` | router, assets, bookmarks, call, check, forms, paging, reply, files, tags, user | rest |
| `web/` | listing, form, tags, actions, bulk, settings, settings_specs, profile_settings, tag_suggestions | web |
| `service/` | admin | service |
| `cli/` | main | client |
| `ui/`, `pages/` | the browser space: components and routes | ui, pages |

A module is `<package>.<name>` in the archwire and in a served endpoint (`/__jac/call/api/web.settings/change_profile`). `PLAN.md` ("Restructure") has the old and new name of every module.

Preview the site: `uv run --with markdown python tools/gaps.py site` then open `site/index.html`.

linkding is MIT licensed, copyright Sascha Ißbrücker. Keep its notice with any code derived from it.
