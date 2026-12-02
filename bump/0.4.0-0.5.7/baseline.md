# Baseline on neojac 0.4.0

Run on 2026-12-01 on branch `bump/0.5.7`, before 0.5.7 was installed. The numbers the port on 0.5.7 must reach.

| Check | Command | Result |
|---|---|---|
| Gaps not resolved | `python3 tools/gaps.py status --brief` | 67: 0 blocker, 20 major, 35 minor, 12 nit |
| Gaps by status | same | 34 open, 33 worked-around, 0 resolved; 0 regressions |
| Compile check | `neojac check` (in `app/`) | exit 0, no output |
| Format check | `neojac fmt --check .` (in `app/`) | exit 0 |
| Tests | `capped --mem 4G -- neojac test -j 2` (in `app/`) | 79 passed; 20 of 20 modules |
| Parity, original | `parity/run.sh` | 214/214 |
| Parity, port | `PARITY_TARGET=port parity/run.sh` | 213/214; the 1 is an expected failure (GAP-045, `parity/test_ui_edit.py`) |
| Guard, original | `PARITY_SUITE=guard parity/run.sh` | 46/46 |
| Guard, port | `PARITY_TARGET=port PARITY_SUITE=guard parity/run.sh` | 46/46 |
| Tag suggestions, port only | `PARITY_TARGET=port PARITY_SUITE=llm parity/run.sh` | 15/15 |
| Persistence | `capped --mem 4G -- tools/check_persistence.sh` | 5 of 5 ok, exit 0 |
