# Walkthrough

Two scenarios: a new repository and an existing repository with drift. The
prompts are intentionally short; the skills ask for the rest.

## Scenario A: a new repository

Assume a new repository with a README and a scaffold, but no Stage/OpenSpec
layer.

### 1. Ask for a dry-run

```text
Use stage-openspec-init for this repository.
Mode: new. Profile: standard.
First do a read-only audit of the repo, git status, AGENTS/CLAUDE/RUNBOOK,
architecture docs, and openspec/. Then show me:
- files you will create or modify,
- placeholders you will replace,
- open decisions,
- toolchain status and install plan,
- validation commands.
Do not write any file until I confirm.
```

A good response includes:

- whether OpenSpec 2.1.0 and Node.js >= 22.20.0 are present;
- whether the directory is a git repository;
- the exact files it will create;
- which facts are unknown and will remain open decisions;
- a statement that no product code will be written.

If the response starts creating files immediately, stop it and ask for the
dry-run again.

### 2. Confirm the plan

Review the file list. For a `standard` profile, expect roughly:

```text
AGENTS.md
CLAUDE.md
docs/architecture.md            # draft; unknowns stay open decisions
docs/workflow/RUNBOOK.md
docs/workflow/templates/stage-brief.md
docs/workflow/templates/traceability.md
docs/workflow/templates/change-map.md
docs/workflow/templates/stage-status.json
docs/workflow/templates/upstream-contract-freeze.md
docs/stages/stage-0-baseline.md
docs/stages/stage-1-<slice>-brief.md
docs/stages/stage-1-<slice>-change-map.md  # only when the Stage plans two or more changes
docs/stages/<stage>/status.json             # the single Stage status source
scripts/governance/
  check_env_level.py
  verify_stage_status.py
  generate_status_docs.py
  run_all.py
  README.md
openspec/config.yaml
openspec/changes/<change>/
  proposal.md
  specs/<capability>/spec.md
  tasks.md
  traceability.md
```

The profiles decide how much governance is generated: `light` skips the Stage
files, `heavy` adds stricter evidence layers and an explicit environment/data
table. The solo developer profile is the default, and no generated file names an
owner, reviewer, approver, or signer.

The change map is the Stage's planning layer, not an OpenSpec artifact: it
records `depends_on`, wave membership with its rationale, which change owns each
directory or capability, and one gate row per wave. A single-change Stage keeps
those facts in brief §4 instead; two or more changes get the map. A wave gate
row is written by the governance script; nobody signs it.

### 3. Check the generated skeleton

The skill should run and report:

```bash
openspec doctor
openspec list
openspec list --specs
openspec validate --all --strict
openspec status --change <change>
git diff --check
python3 scripts/governance/run_all.py --stage <stage>
```

`run_all.py` runs the tool self-checks, verifies the repository, regenerates the
documents, and re-checks consistency in one command. Tool self-checks are hard
failures; repository findings are reported and only escalated with `--strict` or
`CI=true`.

It should also check that no `{{...}}` placeholder remains in generated files,
no `openspec/templates/` directory was created, links resolve, every
requirement has a scenario, and the docs do not claim implementation or
confirmation.

### 4. Confirm G0, then start the first change

```text
Use stage-change-workflow to review the first change.
Show me the lane decision, Stage AC coverage, artifacts, open questions,
and validation results. Do not implement until I explicitly authorize it.
```

G0 is one of the two human confirmations per Stage: you confirm the brief's
scope, non-goals, ACs, and the red lines that apply. Everything after that is
recorded mechanically until the exit confirmation.

Before running an operation, the agent classifies it with
`python3 scripts/governance/check_env_level.py`. Development or test plus
synthetic data and no red line is L1 and runs without asking. A red line —
production or pre-production, real data or real credentials, public exposure,
disabling authentication, `GRANT`/`REVOKE`, new infrastructure, an irreversible
operation — is always L2 and always stops for your confirmation.

A passing unit test is not Stage acceptance; a real-data AC is not passed until
it has real evidence. The evidence baseline is `evidence_baseline.commit_sha`
plus a clean working tree; no CI run id is required.

### 5. Archive, then exit

When the change is complete:

```text
Check the archive gate for change <name>.
Report missing tasks, traceability evidence, validation, and document sync.
Do not run openspec archive until I confirm.
```

The archive gate is a mechanical record: tasks complete or explicitly deferred,
traceability has evidence, `openspec validate --all --strict` passes, and the
documents agree with `docs/stages/<stage>/status.json`. The agent still shows the
`openspec archive` command and waits for you to authorize it; it never archives
on its own.

After archiving, the Stage still needs its own exit confirmation (E): all
required changes archived, Stage AC evidence, report, and
`python3 scripts/governance/verify_stage_status.py --stage <stage> --check-docs`
passing. Nobody declares a Stage exited on your behalf.

## Scenario B: an existing repository with drift

Assume a repository already has `AGENTS.md`, a Stage brief, and OpenSpec, but
the README says the backend is a placeholder while code exists, and an old
script still references `openspec/templates/`.

### 1. Ask for an audit

```text
Use stage-project-bootstrap to audit this repository's Stage/OpenSpec governance.
Do not create missing files. Report:
area | finding | severity | proposed action
Check links, commands, Stage/OpenSpec status, deprecated template-copy flows,
and whether docs claim capabilities that are not implemented.
```

### 2. Expect a minimal repair plan

A good response separates:

- stale links/commands that can be fixed directly;
- status drift that needs evidence;
- missing governance files (hand off to `stage-openspec-init`);
- changes that need a new OpenSpec change rather than a doc edit.

It should not rewrite history, bulk-create Stages, or silently delete old
scripts.

### 3. Confirm and verify

```text
Apply only the minimal repair plan. Show the diff before deleting anything.
After the edits, run openspec validate --all --strict, git diff --check,
and python3 scripts/governance/run_all.py --stage <stage>.
```

If a document's status block disagrees with `docs/stages/<stage>/status.json`,
regenerate it with `python3 scripts/governance/generate_status_docs.py --stage
<stage> --sync` instead of editing the block by hand.

If the governance layer is missing entirely, `stage-project-bootstrap` should stop
and hand off to `stage-openspec-init` rather than creating a new layer.

## What good looks like

- The agent knows which lane it is in: Stage, change, or Fast Track.
- The Stage brief names ACs and changes; it does not restate behavior.
- The change has one vertical slice, not a program-sized bundle.
- Traceability starts unverified and becomes evidence-backed only when evidence
  exists.
- Archive and Stage exit are separate decisions.
- Stage state lives only in `docs/stages/<stage>/status.json`; documents carry the
  generated status block and nothing else.
- L1 work runs without asking; a red line stops and asks.
- Every unknown is written down; nothing is invented.

## Common mistakes

| Mistake | Correction |
|---|---|
| Creating a change with no Stage/AC link | Read the Stage brief and map the AC, or record why it is standalone |
| Using `Fast Track` for a behavior change | If behavior or contract changes, use a change |
| Treating `openspec status` as approval | It reports artifacts/tasks, not acceptance |
| Naming an owner, reviewer, or approver in a generated document | Name the change that owns a path or capability; people are not part of the model |
| Hand-editing a status block | Run `generate_status_docs.py --stage <stage> --sync`; `verify_stage_status.py --check-docs` will fail otherwise |
| Deleting an assertion or broadening a skip to pass a gate | Fix the cause; never weaken the check |
| Running a red-line operation as L1 | Production, real data, public exposure, auth changes, `GRANT`/`REVOKE`, new infrastructure, and irreversible operations always stop for confirmation |
| Putting a deletion and a creation in one change | Split them; a deletion-only change uses a `*-cleanup` name |
| Bulk-creating Stage 2–10 | Create only the current Stage and one first change |
| Copying a historical template tree | Use `openspec new change` + `openspec instructions` |
| Marking real-data ACs passed from a unit test | Mark them not passed until real evidence exists |
