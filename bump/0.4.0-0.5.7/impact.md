# Impact on this project, 0.4.0 to 0.5.7

## jac.toml keys removed, still used (0)
- none

## jac.toml keys we use whose meaning changed (read their docs) (3)
- [\<abstraction\>]: <abstraction>.plugin: default, meaning changed; used in app/jac.toml
- [check.lint]: check.lint.ignore: meaning changed; used in plugins/linkauth/jac.toml, plugins/rest_bridge/jac.toml, libraries/token_header/jac.toml, libraries/refusal/jac.toml, app/jac.toml
- [project]: project.kind: meaning changed; used in plugins/linkauth/jac.toml, plugins/rest_bridge/jac.toml, libraries/token_header/jac.toml, libraries/refusal/jac.toml

## Lint rules removed (0)
- none

## Lint rules changed (2)
- strip-comments: fix: `yes: deletes it` -> `yes: deletes it, or moves it to notes under `notes = true``
- strip-docstrings: fix: `yes: deletes it` -> `yes: deletes it, or moves it to notes under `notes = true``

## Environment variables removed (0)
- none

## Commands removed (0)
- none

## Options removed (2)
- absorb --tree: gaps/GAP-002-neojac-absorb-needs-a-jactoml-first.md, gaps/GAP-003-neojac-absorb-takes-packagejson-but-nothing.md
- arch --text: gaps/GAP-058-neojac-arch-draws-one-project-the.md, journal/2026-11-23.md, journal/2026-12-01.md, .claude/skills/refactor-pass/SKILL.md, .claude/skills/find-existing/SKILL.md, .claude/skills/close-milestone/SKILL.md

## Diagnostic codes no longer mentioned (0)
- none

## Plugins or abstractions removed (0)
- none

## Pages removed (0)
- none

## Gaps citing pages that changed (re-test these first) (63)
- GAP-002-neojac-absorb-needs-a-jactoml-first: reference/commands, toolchain/packages
- GAP-003-neojac-absorb-takes-packagejson-but-nothing: interop/index, reference/commands, toolchain/build, toolchain/packages
- GAP-004-neojac-port-check-printed-a-typescript: interop/port-javascript, toolchain/port
- GAP-005-neojac-docs-section-takes-a-map: toolchain/packages
- GAP-006-neojac-port-refuses-197-of-251: toolchain/port
- GAP-007-neojac-port-refuses-python-with: interop/port-python
- GAP-008-neojac-port-refuses-python-decorators-including: interop/port-python
- GAP-009-neojac-port-refuses-python-tryexcept: interop/port-python
- GAP-010-neojac-port-refuses-python-super: interop/port-python
- GAP-011-neojac-port-refuses-a-python-class: interop/port-python
- GAP-012-neojac-port-refuses-python-args-kwargs: interop/port-python
- GAP-013-neojac-port-refuses-python-lambda-and: interop/port-python
- GAP-014-neojac-port-refuses-python-bytes-literals: interop/port-python
- GAP-015-neojac-port-refuses-a-modulelevel-name: interop/port-python
- GAP-016-neojac-port-refuses-a-python-attribute: interop/port-python
- GAP-017-neojac-port-refuses-a-python-default: interop/port-python
- GAP-018-neojac-port-refuses-javascript-arrow-functions: interop/port-javascript
- GAP-019-neojac-port-refuses-javascript-import: interop/port-javascript
- GAP-020-neojac-port-refuses-javascript-classes-that: interop/port-javascript
- GAP-021-neojac-port-refuses-javascript-tagged-templates: interop/port-javascript
- GAP-022-neojac-port-refuses-javascript-values-whose: interop/port-javascript
- GAP-023-neojac-port-refuses-a-javascript-object: interop/port-javascript
- GAP-024-neojac-port-check-says-nothing-about: toolchain/port
- GAP-025-neojac-test-runs-on-an-inmemory: apps/data, toolchain/test
- GAP-026-languagetests-does-not-say-that-every: language/tests, toolchain/test
- GAP-027-accounts-are-kept-by-the-auth: apps/data, apps/server
- GAP-028-e1146-flags-a-wire-name-that: language/modules-wiring
- GAP-029-a-served-app-rejects-a-node: apps/data
- GAP-030-restspec-serves-get-and-post-only: apps/server, apps/stdjac-server
- GAP-031-restspec-path-is-exact-and-the: apps/pages, apps/server, apps/stdjac-server
- GAP-032-no-documented-way-for-a-restspec: apps/crossings, apps/server, apps/stdjac, apps/stdjac-server
- GAP-033-a-restspec-route-answers-only-200: apps/server
- GAP-034-the-accounts-auth-plugin-reads-only: apps/server, apps/stdjac-server
- GAP-035-allroots-is-empty-in-a-neojac: apps/stdjac
- GAP-036-a-transport-plugin-must-print-the: apps/server, apps/stdjac, skills/building-an-app/SKILL
- GAP-037-no-way-to-extend-the-standard: apps/plugins, apps/server, apps/stdjac-server
- GAP-038-neojac-test-says-the-test-runner: toolchain/test
- GAP-039-a-transport-bound-to-one-space: apps/plugins
- GAP-040-an-admin-command-cannot-act-on: apps/data
- GAP-041-int-is-64bit-int-of-a: language/numbers
- GAP-042-page-examples-in-the-docs-and: apps/pages
- GAP-043-a-page-that-builds-an-obj: apps/components, apps/crossings, apps/pages
- GAP-044-a-page-route-puts-its-parameters: apps/pages
- GAP-045-a-browser-page-cannot-answer-a: apps/pages
- GAP-046-the-accounts-plugin-has-no-setting: apps/server
- GAP-047-a-component-prop-and-a-has: apps/components
- GAP-048-a-name-wired-into-a-module: reference/diagnostics/e11-1
- GAP-049-no-filestorage-abstraction-nine-abstractions-and: apps/data, apps/plugins
- GAP-050-the-accounts-plugin-cannot-be-extended: apps/plugins, apps/server
- GAP-051-an-auth-plugin-cannot-reach-root: apps/data, apps/plugins, apps/stdjac-server
- GAP-052-app-code-cannot-read-who-the: apps/data, apps/pages
- GAP-053-an-app-cannot-call-its-auth: apps/pages, apps/server, apps/stdjac-server
- GAP-054-an-auth-plugin-cannot-say-why: apps/stdjac-server
- GAP-055-on-a-first-start-the-data: apps/plugins
- GAP-056-neojac-check-in-a-plugins-own: apps/plugins
- GAP-057-a-post-to-a-path-that: apps/pages
- GAP-059-an-auth-plugin-is-not-told: apps/stdjac-server
- GAP-060-an-endpoint-refuses-null-for-a: apps/crossings
- GAP-064-neojac-test-has-no-time-limit: toolchain/test
- GAP-065-a-pages-session-token-is-kept: apps/pages
- GAP-066-app-code-has-no-documented-way: apps/plugins
- GAP-067-neojac-port-check-on-linkdings-bookmarks: toolchain/port
- GAP-068-byerror-carries-only-a-message-with: language/by-and-sem
