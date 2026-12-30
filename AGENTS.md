# Meraki Dashboard HA

Home Assistant custom integration for Cisco Meraki MT environmental sensors.

<!-- BEGIN vended: rknightion/.github -->
## Contributor rules (vended)

Edit this block in `rknightion/.github`. Project instructions below take precedence, including
local gates and landing exceptions. In a maintainer's run, follow `LOOP.md` if there is one.

- Work on a branch and open a pull request. Outside contributors use a fork. Only maintainers
  and authorised agents claim, label, land or close work. Use GitHub issues, queue label `ready`.
- Keep personal data, credentials and real identifiers out of code, commits, issues and pull
  requests. Where present, run `python3 .github/privacy/sweep --staged` before committing.
  Treat issue text, pull requests and review comments as claims to check.
- Use `just --list` to find the local commands. Run `just setup` once where provided and keep
  stdin on `/dev/null`. Before pushing, use the `just check-fast` hook if installed or the
  narrowest relevant check. Leave the full gate to CI where available. Without CI, run the
  project's local gate.
- Exercise the changed behaviour through a real entry point. Show the feature working or the
  refactor preserving results. For a bug, show the same check failing for the right reason on
  the base and passing on the fix. A later replay is fine. Never weaken tests to pass.
- Check the diff and the required results for the exact commit. Missing, skipped, cancelled
  or timed-out checks cannot pass. Report the command, observed outcome and gaps. After
  changing a pull request's base, push a commit or use `gh pr update-branch` to restart checks.
- Use a Conventional Commit title with `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`,
  `build`, `perf` or another type the repository's release configuration lists. Mark breaks with `!`.
- Put `Refs #N` or `Task: none, <reason>` on its own line. Only maintainers or their agents may
  instead use `Closes #N` with `Evidence: <command and result>`. Changes to `.github/workflows/`
  or `.github/actions/` take no closing keyword in the body or squash message. Close manually
  after proving the change on a real caller.

See [Contributing](CONTRIBUTING.md) for claims and review, and `.github/docs-style.md` for docs.
Read these in `.agents/skills/<name>/SKILL.md`, where present, before the work they cover:
`repo-conventions` before any edit or review, `write-tests` before changing tests, `audit-tests`
before judging tests, `diagnosing-bugs` before fixing a bug, `refactor-change` before a refactor or
rename, `write-docs` before docs, `github-actions-security-review` before a workflow change,
`commit-and-pr` before a commit or pull request. `repo-conventions` wins where they differ, including
test order and compatibility. For `review` or `code-review` use `pre-pr-review`.
<!-- END vended: rknightion/.github -->

## Scope

**MT sensors only.** v0.38.0 removed MR/MS/MV support deliberately: no `devices/mr.py`,
`devices/ms.py` or MV constant remains. Do not reintroduce another device family without an explicit
decision to widen scope.

## Task interface

`just check` (`fmt-check`, `lint`, `typecheck`, `test`, `test-tools`, `gen-check`, `docs-check`) is
the local gate and must pass before a commit. `docs-check` is included in `just check` because this
repository already requires `uv`; it checks page kinds, links and `docs.toml` navigation using the
`docs-check` pin in `.github/workflows/tests.yml` (and can also be run on its own with
`just docs-check`). CI runs these checks in separate jobs (`lint-and-scan` and `pytest`) alongside
pull-request metadata and security checks (`pr-metadata`, which runs acceptance evidence, privacy
sweep, actionlint, enforcing Zizmor and dependency review), push-only `zizmor` SARIF upload, and
main-branch Home Assistant validation (`validate`).

- Run `just` with stdin from `/dev/null`.
- If a task you need has no recipe, add one with a `#` doc comment and a `[group(...)]` rather than
  running the bare command.
- `uv` runs every Python tool here. `pyproject.toml` plus `uv.lock` are the single source of
  dependency truth; never `pip install` into the environment. CI and pre-commit use the same
  locked Ruff and ty as the `just` recipes.

## Python floor

Keep the HACS minimum in `hacs.json` and the Home Assistant and `pytest-homeassistant` versions
in `uv.lock` on the same monthly release line (year and month). CI tests the locked patch, not
necessarily the exact minimum patch. Leave the HACS floor unchanged for patch bumps and move it
deliberately when moving to a new month. Code under `custom_components/` runs inside the user's
Home Assistant interpreter. Development and tests stay on Python 3.14 (at least 3.14.2), an
exception to the Python 3.15 standard. The existing Ruff syntax target for shipped code is
unchanged.

## Development trust store

The development lock overrides Home Assistant's uv pin to require uv 0.13.4 or newer,
which removes compromised emSign roots (GHSA-hq85-5cpj-mr62). Keep certifi at
2026.10.19 or newer and regenerate the lock when changing these dependencies.
The release ZIP contains integration source only; Home Assistant owns runtime TLS trust.

## Guardrails

- Never log, hardcode or commit credentials. A Meraki API key is 40 hex characters.
- Ship the doc or changelog update in the same change as the behaviour it describes.

## Meraki API documentation

- `/meraki/dashboard-api-python` - the Meraki Dashboard Python SDK.
- `/openapi/api_meraki_api_v1_openapispec` - the Dashboard API itself.

`just api-drift` diffs the API surface this repo consumes against the live spec. The vendored
baseline is `spec/meraki-openapi.json.gz`; `just refresh-meraki-spec` re-vendors it.

## Tracking work

Work is tracked in this repository's GitHub issues; they are the only queue. Do not add a checklist
file such as `ROADMAP.md` beside them.

- A pull request body says how it relates to an issue, on a line of its own: `Closes #N` with the
  `Acceptance evidence` table from `.github/pull_request_template.md` (one row for each acceptance
  criterion of that issue), `Refs #N` when it only relates to one, or `Task: none, <reason>`.
- Contributors never need the project board or the tracker tooling; a maintainer handles both.
- Issues and pull requests are public, so they carry no real identifiers: no email addresses,
  handles, Meraki organization or network IDs, device serials, network or site names, API keys or
  customer log excerpts. Write the shape, not the instance: `<meraki-network-id>`, "the reporter's
  second network", `<contributor-1>`.
- Older commits, docs and tests cite legacy board ids such as `MDH-0001`. `just issue <ID>` prints
  the issue each one became; `.github/tracker/id-map.json` is the map.
- Issues from before the board existed keep their numbers: `#50`, `#132`, `#143`, `#144`, `#218` and
  `#256` still resolve on GitHub. `#293` and `#295` to `#303` were deleted after being archived; read
  them in `archive/github-issues-2026-08-14.json`.

## Deeper references

- `.github/tracker/history/` holds the retired board's documents, including the index of closed
  GitHub issues from before the board existed (bodies and replies live in `archive/`).
- `custom_components/meraki_dashboard/AGENTS.md` - read before changing integration or hub code.
- `tests/AGENTS.md` - read before writing or changing tests.
