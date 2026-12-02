# What 0.5.7 adds, and what the project does with it

2026-12-02. Adopt only what removes a workaround or serves `PLAN.md`. Read from the diff and from `neojac docs`, and run where it says so.

| New thing | Decision | Why |
|---|---|---|
| `[fmt] notes = true`, the notes annex | **adopted** | The lint policy of 0.5 asks for it; it replaced every comment and docstring, with every marker and module description kept (`lint-trial.md`). |
| `[auth] registration`, `session_seconds` (abstraction settings) | **adopted** | `app/jac.toml` sets both; GAP-046 is resolved by it. |
| `NEOJAC_TELEMETRY=off` in `.claude/settings.json` | **adopted** | The statistics are sent by `build`, `test`, `install` and `dev`; the variable keeps them off for the agent and leaves the machine's own choice alone. |
| The `files` abstraction, `File`, `@accepts`, `local_files` | **later, a slice of its own** | It would replace the base64 text in `Asset.data` and `Favicon.data` (GAP-049, resolved on 0.5.7, its workaround still in the code). A `File` was kept and read back after a restart. The bridge must then serve `/__jac/files` or the paths linkding uses. |
| Each test runs alone, in its own directory (`NEOJAC_TEST_DIR`) | **adopted** | GAP-026 is resolved; three tests now assert on whole lists. The full run is slower on a cold cache (8 minutes against 2 at `-j 2`). |
| `llm` plugin `rates`, `ByUsage.cost` | **later** | See below. |
| Libraries as pages, `[spaces.<space>.headers]`, `dom` `ui`, no-bundler spaces | **no** | The app's React page with a bundler works and no gap asks for them. |
| A page's own sign-in functions (`sign_in_with`, `sign_in_asks`) | **no** | They give the page a Session, which is not what GAP-053 needs (server code calling the plugin). |
| `address_checked`, the `mail` abstraction, `smtp`, mailed links, the device sign-in | **no** | linkding mails nothing; `linkauth` refuses the new steps. |
| `accountbook` | **no** | It does not resolve from outside neojac's tree (GAP-050). |
| `neojac port` in a project, `absorb --check`, `--record`, `--json` | **no** | The port is done by hand; they serve a repository being taken in. `absorb --check` is noted in `CLAUDE.md` and the `port-unit` skill. |
| `neojac arch --diff`, `--at`, `--steps`, `neojac code`, `agent`, `mcp`, `turns` | **later**, `arch --diff` | `arch --diff --mermaid` could draw what a branch changes for a pull request. The rest are tools for working with an agent in a browser. |
| `neojac launch` | **no** | It deploys to a hosting platform; linkjac is not deployed. |
| `neojac update` | **adopted as off** | `NEOJAC_UPDATE=off`; the version changes only through `/bump-neojac`. |
| `--place`, `kind = "place"`, `[provides]` | **no** | One place, this machine. |
| `openai` `llm` plugin, `@reads`, `ByTool` values, `latest_turns` | **no** | The tag suggestions use one `by llm()` call and no tools. |
| Skills `adopting-a-repository`, `building-a-game` | **no** | Installed with the rest; neither concerns this project. |

## The 0.5.7 skills

`neojac skills install --to .claude/skills` (the old folder is in `~/.claude-scratch/linkjac/bump-0.5.7/skills-0.4.0`). Added: `adopting-a-repository`, `building-a-game`. Changed (14): `building-an-app`, `language-models-and-agents`, `memory-and-ownership`, `pages-and-components`, `porting-from-python`, `porting-from-the-reference-design`, `resolving-diagnostics`, `starting-a-project`, `testing-and-formatting`, `using-c-and-rust`, `using-npm-packages`, `using-python-packages`, `writing-a-plugin`, `writing-jac`. Our own skills were not touched by the install. The new skills were not read against the docs for contradictions.

## Is the cost of a model call visible to the app?

**Yes, once `rates` is set.** `neojac docs language/by-and-sem`, heading "The model plugins": `[llm.anthropic] rates = { <model> = [input, output, cache read, cache write] }`, dollars for a million tokens, gives each `ByUsage` a `cost`, which `on_usage` receives after each request; with no rate for the model `cost` is `None`.

- **Run, against the stand-in model only** (`parity/model_stand_in.py`, 1 input and 1 output token, a made-up rate of 5 and 25): `usage: 1 1 1 claude-opus-5-5 3e-05` with `rates` set, and `None` in its place without it. No real provider was called, so no real price was seen.
- **What the app would need:** `rates` for `claude-opus-5-5` in `app/jac.toml`, which are the user's to know and are not set, and an `on_usage` in the server, which the app does not register. Neither run of the real models of M7 kept a count or a cost. Decision: later.
