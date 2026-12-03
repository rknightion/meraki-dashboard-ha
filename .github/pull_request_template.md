## What changed

The change in a few sentences, naming the files or areas it touches.

## Why

The problem it solves, with a link to the issue or bug report.

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation
- [ ] CI / build / chore

## Verified

What you ran or observed, with before and after where behaviour changed. `just check` is the gate. Say whether you verified against real Meraki hardware or against the test builders only (no test organization holds every model). Never paste real identifiers.

## Not verified

What you did not run or could not observe. Write "nothing" only if that is true.

## Checklist

- [ ] `just check` passes
- [ ] `just gen` run and `docs/supported-entities.md` committed when the entities change
- [ ] Translation keys added to `en`, `de`, `es` and `fr` for any new sensor (nothing catches a missing key)
- [ ] Tests added or updated where it makes sense
- [ ] The title is a [Conventional Commit](https://www.conventionalcommits.org/) subject
- [ ] No Meraki organization or network IDs, device serials, network names, API keys or other real identifiers in the change

<!-- BEGIN vended: rknightion/.github -->

## Issue

<!-- Closes #<number> on a line of its own for each issue of this repository this change completes (Closes owner/repo#<number> means the same). Refs #<number> when it only relates to one. A change with no issue says "Task: none, <reason>" on a line of its own. -->

## Acceptance evidence

<!-- A change that closes an issue needs one line of its own here: "Evidence: <command and result>", the command you ran and what it showed. With that line, delete the table below. The table is the longer form, for when each acceptance criterion needs its own proof: one row per acceptance criterion of every issue this change closes, copied exactly from the issue's "- [ ] ACn" list. Evidence class is code, live or browser. In Proof, put repository paths in backticks, and write anything else (a command, a read-back, a run) without them. Delete the example row. Leave the table out when the change closes no issue. -->

| Issue | AC  | AC text                                 | Evidence class | Proof                                  |
| ----- | --- | --------------------------------------- | -------------- | -------------------------------------- |
| #N    | AC1 | The acceptance criterion, word for word | code           | `path/to/the_test.go` TestWhatItProves |

<!-- END vended: rknightion/.github -->
