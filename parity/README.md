# Parity checks

Black-box checks that run the same requests against the original linkding and the Jac port, and compare the answers.

- Build them in M0, against the original only. They must pass there before any Jac exists.
- Written in Python with `pytest` and `httpx` (API) and Playwright (UI). They are our tooling, not part of the port.
- Run them through uv so nothing is installed globally: `uv run --with pytest --with httpx --with playwright pytest parity/` (Playwright also needs its browsers: `uv run --with playwright playwright install chromium`).
- The target is a base URL: `LINKDING_URL=http://127.0.0.1:8000 pytest parity/` for the original, another URL for the port.
- One command runs everything and writes `{"passed": n, "total": m}`: `parity/run.sh`. Against the original (default) it writes `parity/results.json`; `PARITY_TARGET=port parity/run.sh` builds `app/`, serves it on a fresh data directory, builds both apps (`api` and `cli`), exports the CLI's path as `PARITY_CLI` (the Netscape checks use it; with it unset they use the original's web form and export view), has the superuser make three users (`parity`, `parity2` for `test_api_isolation.py`, `parity3` for the background jobs) and gives each an API token and writes `parity/results-port.json`. Report the two counts separately: the original's is the baseline, the port's is parity.
- The address guard has its own suite, `PARITY_SUITE=guard parity/run.sh` (and with `PARITY_TARGET=port`): `guard_checks.py` run by `netns.sh` in an unprivileged network namespace where private, link-local, IPv6 and public addresses sit on the loopback device; it writes `results-guard.json` and `results-guard-port.json`. Needs `unshare`, `ip`, `openssl` and a warm uv cache (nothing outside the namespace is reachable).
- Compare behaviour that a user or API client can see: status codes, JSON fields, filters, ordering, error bodies, redirects, rendered text. Ignore ids, timestamps and ordering the original does not promise.
- A check that cannot pass on the port is never deleted or skipped. Log the gap, and mark the check `expected_gap("GAP-nnn")` so it still runs.
- Both targets start from nothing on every run, each on a new temporary data directory (the original's through `original_settings.py`), and `run.sh` stops if a parity account is not empty at the start. `reference/linkding/data` is neither read nor written.
- `PARITY_TARGET=port PARITY_SUITE=llm parity/run.sh` runs `llm_checks.py`: tag suggestions, a feature linkding does not have, so the original has nothing to compare. The model is `model_stand_in.py` on 127.0.0.1:9200; no run uses a real key or reaches a provider. Its count is the port's own and is not parity.
