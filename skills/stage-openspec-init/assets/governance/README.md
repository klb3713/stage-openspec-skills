# Governance tools (`scripts/governance/`)

Four stdlib-only Python scripts (Python 3.9+, no third-party imports, no network)
that enforce the mechanical part of the solo governance profile: rules that are
cheap and prevent real accidents. There is no authorization envelope, no owner,
no signer, no deadline and no SLA. The scripts start no services, connect to no
database, and change no product code.

Copy this directory into a target repository at `scripts/governance/`. The
repository root is resolved from the script location (two levels up) and can be
overridden with `--root`. Stage documents are expected at
`<docs-dir>/stages/<stage>/`, where `--docs-dir` defaults to `docs`.

## One daily command

```bash
python3 scripts/governance/run_all.py --stage stage-1 --gate G1-M
# exit 0: tool self-checks passed; repository findings are printed as FINDING
# exit 1: a tool self-check failed, or findings were escalated with --strict / CI=true
```

`run_all.py` separates two kinds of result so that real drift in the repository
is never reported as a broken tool:

| Kind | What it covers | Effect |
|---|---|---|
| Tool self-checks | classification self-test, status verifier self-test, status doc generation + sync, docs consistency recheck | hard failure (exit 1) |
| Repository state | verification of `<docs-dir>/stages/<stage>/status.json` | printed as FINDING; escalated to failure only with `--strict` or `CI=true` |

A repository ERROR is a governance finding. **Do not delete an assertion to make
it pass.**

## Enforced (errors) vs. reported (warnings)

Errors, enforced by `verify_stage_status.py`:

- `schema_version` must be `stage-status.v1`, and `stage` must match the directory name.
- A `machine` gate must not be signed off by a person (`GATE_KIND`).
- Every `deferred` item needs `id`, `what`, `successor_change`, and `status` must be `deferred`.
- An `upstream_contracts` entry in state `UNSPECIFIED` needs a `successor_change`.
- A `downstream` entry must not set `blocks_on_archive: true`.
- With `--gate <id>`: the evidence baseline needs `commit_sha` and `git status --porcelain` must be empty.
- With `--check-docs`: `STATUS.generated.md` and every status block in `generated_targets` must match `status.json` byte for byte.

Warnings, reported and non-blocking unless `--strict` is given:

- a gate marked `pass` with neither `evidence` nor `signer`;
- a downstream stage that may start but declares no frozen interface contract.

## Red lines always stop for confirmation

`check_env_level.py` classifies a command before it runs. A red line is always
L2 and exit code 2, which means stop and ask the user — the script never
authorizes anything:

```bash
python3 scripts/governance/check_env_level.py \
  --command "alembic upgrade head" --env dev-test \
  --target "db.example.internal:3306/example" --data synthetic \
  --emit-evidence docs/reports/governance/env-level.jsonl
```

Red lines: production or pre-production keywords, real data or credentials,
public exposure, disabled authentication. Also L2: any environment outside
`dev`/`test`/`dev-test`/`local`, any data other than `synthetic`, and any command
containing `GRANT` or `REVOKE`. Everything else is L1 and may proceed.
Exit codes: `0` = L0/L1, `2` = L2, `3` = configuration error. Run
`--self-test` to see the built-in classification cases.

## Scripts

| Script | Purpose |
|---|---|
| `check_env_level.py` | mechanical command classification, L0/L1/L2 + reason, optional evidence line |
| `verify_stage_status.py` | validates the status source of truth, the governance rules and generated-document consistency |
| `generate_status_docs.py` | renders `STATUS.generated.md` and syncs the status block into `generated_targets` |
| `run_all.py` | the one command above; runs both self-tests, verifies, generates and rechecks |

Each script has a `--self-test` that exercises its own rules; run it to see the
covered cases and the pass count.

### `verify_stage_status.py`

```bash
python3 scripts/governance/verify_stage_status.py --stage stage-1
python3 scripts/governance/verify_stage_status.py --stage stage-1 --check-docs --docs-only
python3 scripts/governance/verify_stage_status.py --stage stage-1 --gate G1-M --strict --json
python3 scripts/governance/verify_stage_status.py --self-test
```

`--docs-only` reports `DOC_*` errors only, for judging generated-output freshness
in isolation; a full run also reports real repository drift. `--strict` turns
warnings into failures. Exit codes: `0` no errors, `1` errors, `3` configuration
error.

### `generate_status_docs.py`

```bash
python3 scripts/governance/generate_status_docs.py --stage stage-1 --stdout
python3 scripts/governance/generate_status_docs.py --stage stage-1 --sync
```

The source of truth is `<docs-dir>/stages/<stage>/status.json`. The products are
`<docs-dir>/stages/<stage>/STATUS.generated.md` and the status block injected
into every path in `generated_targets`, delimited by exactly:

```
<!-- BEGIN STATUS.GENERATED (<stage>) -->
...
<!-- END STATUS.GENERATED (<stage>) -->
```

`generated_targets` entries are repository-root relative paths. Each target must
already contain the marker pair; a missing marker is an error, never a silent
insert. Generated content depends only on `status.json` and contains no current
date, so it can be compared byte for byte.

## Not required by this profile

Authorization envelopes and signatures, owner / reviewer / signer, deadline / SLA
default actions, WIP time boxes, open-decision caps, mandatory `ci_run_id`, and
`AUTH_*` checks are all out of scope.
