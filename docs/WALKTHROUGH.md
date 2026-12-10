# Walkthrough

Two scenarios: a new repository and an existing repository with drift. The
prompts are intentionally short; the skills ask for the rest.

## Scenario A: a new repository

Assume a new repository with a README and a scaffold, but no Stage/OpenSpec
layer.

### 1. Ask for a dry-run

```text
Use stage-openspec-init for this repository.
Mode: new. Profile: lite.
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

Review the file list. For the `lite` profile, expect roughly:

```text
AGENTS.md
CLAUDE.md
docs/workflow/RUNBOOK.md
docs/workflow/templates/stage-brief.md
docs/workflow/templates/change-map.md
scripts/governance/
  check_env_level.py
  README.md
openspec/config.yaml
openspec/changes/<change>/          # only when you name the first slice
  proposal.md
  specs/<capability>/spec.md
  tasks.md
```

Everything else is lazy:

- `docs/stages/stage-1-<slice>-brief.md` appears only when a Stage-lite trigger
  fires — two or more changes for one outcome, a domain or capability boundary,
  a new security/data/public-API boundary, work spanning sessions, or your own
  request;
- `docs/stages/stage-1-<slice>-change-map.md` appears only when two in-flight
  changes write the same directory or capability, when changes run in parallel,
  or when one change must wait for another;
- `docs/architecture.md` is a draft, written only when the interview produced
  components and constraints worth recording.

The profiles decide how much governance is generated: `lite` is the default and
generates no Stage documents, `heavy` adds an architecture draft and one Stage
brief for the first slice. The solo developer profile is the default posture, and
no generated file names an owner, reviewer, approver, or signer.

The mini change map is a delivery's planning layer, not an OpenSpec artifact: it
records `depends_on`, which change owns each directory or capability, and the
archive order. There are no waves and no per-change gate rows. Without a map, the
standing rule is enough: changes that write the same capability archive one at a
time, with `openspec validate <change-name> --strict` between them.

### 3. Check the generated skeleton

The skill should run and report:

```bash
openspec doctor
openspec list
openspec list --specs
openspec validate <change> --strict
openspec status --change <change>
git diff --check
python3 scripts/governance/check_env_level.py --self-test
```

It should also check that no `{{...}}` placeholder remains in generated files, no
`openspec/templates/` directory was created, links resolve, every requirement has
a scenario, and the docs do not claim implementation or confirmation. There is no
stage status file, generated status block, traceability matrix, or gate runner to
run — `scripts/governance/` holds only the environment classifier.

### 4. Start the first change

```text
Use stage-change-workflow to review the first change.
Show me the lane decision, artifacts, open questions, and validation results.
Do not implement until I explicitly authorize it.
```

The lane decision is the first thing you should see: Fast Track, light-change,
or Stage-lite, with the reason. The report has a fixed shape — `Lane`, `Why`,
`Artifacts`, `Validation`, `Verified`, `Not verified`, `Open decisions`,
`Next action` — so an unverified item cannot hide behind a summary. A single
behavior change is a light-change and gets no Stage. If a trigger fired, the
agent presents a one-page brief and waits for G0 — your confirmation of scope,
non-goals, acceptance conditions, and the red lines that apply — before anything
is implemented.

Confirmations are triggered by risk, not by lane. Before running an operation,
the agent classifies it:

```bash
python3 scripts/governance/check_env_level.py --command "start local postgres" --env dev --data synthetic
```

Development or test plus synthetic data and no red line is L1 and runs without
asking. A red line — production or pre-production, real data or real credentials,
public exposure, disabling authentication, `GRANT`/`REVOKE`, new infrastructure,
an irreversible operation — is always L2 and always stops for your confirmation;
the script classifies, it never authorizes. The agent also stops when the
confirmed scope, acceptance condition, or lane changes.

A passing unit test is not delivery acceptance; a real-data acceptance condition
is not passed until it has real evidence.

### 5. Archive, then exit

When the change is complete:

```text
Check the archive readiness for change <name>.
Report missing tasks, validation, and what is not verified.
Do not run openspec archive until I confirm.
```

Archive readiness is mechanical: every task is complete or explicitly deferred with
a reason, evidence is real command output (real-data acceptance conditions are
evidenced or marked `not passed`), the main spec updates are consistent, a
Stage-lite brief has evidence in the acceptance row for this change, and a change
that writes the same capability as another is already archived or waits.
`openspec validate <change-name> --strict` must pass. The agent shows the
`openspec archive` command and waits for you to authorize it; it never archives
on its own. If your original request already asked to implement and archive, it
does not ask again.

A Stage-lite delivery then needs its own exit confirmation (E): one full-tree
`openspec validate --all --strict` run, every required change archived, every
acceptance condition evidenced in the brief's acceptance table or marked `not
passed`, and your confirmation. Nobody declares a delivery
exited on your behalf, and archiving a change is never delivery exit.

## Scenario B: an existing repository with drift

Assume a repository already has `AGENTS.md`, a Stage brief, and OpenSpec, but the
README says the backend is a placeholder while code exists, an old script still
references `openspec/templates/`, and `docs/stages/<stage>/status.json` plus a
generated status block are still in place.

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
- claims that need evidence before they can be changed;
- missing governance files (hand off to `stage-openspec-init`);
- changes that need a new OpenSpec change rather than a doc edit;
- an older governance layer that should be migrated.

It should not rewrite history, bulk-create Stages, or silently delete old scripts.

### 3. Confirm and verify

```text
Apply only the minimal repair plan. Show the diff before deleting anything.
After the edits, run openspec validate --all --strict and git diff --check.
```

If the repository still has a stage status file, generated status blocks, a
traceability matrix, a wave-gated change map, per-change evidence folders, or
status/gate scripts, the same skill migrates it: fold the state into the brief,
fold traceability into the brief's acceptance table, compress the change map to
dependencies and ownership, then delete the status files, marker blocks,
matrices and scripts — keeping `check_env_level.py` and its `README.md`. Every
deletion needs a diff and your explicit confirmation. Afterwards, a grep for
`STATUS.GENERATED`, `status.json`, `run_all.py`, `verify_stage_status`,
`generate_status_docs`, or `traceability` should return nothing.

If the governance layer is missing entirely, `stage-project-bootstrap` should stop
and hand off to `stage-openspec-init` rather than creating a new layer.

## What good looks like

- The agent names the lane and the reason: Fast Track, light-change, or
  Stage-lite.
- A single change gets no Stage; a brief appears only when a trigger fired.
- The Stage brief names acceptance conditions and changes; it does not restate
  behavior.
- The change has one vertical slice, not a program-sized bundle.
- Acceptance conditions start unverified and become evidence-backed only when
  evidence exists, in the brief's acceptance table.
- Archive and delivery exit are separate decisions.
- Change state is OpenSpec task checkboxes and `openspec status --change <name>`;
  there is no status file to keep in sync.
- L1 work runs without asking; a red line stops and asks.
- Every unknown is written down; nothing is invented.

## Common mistakes

| Mistake | Correction |
|---|---|
| Creating a Stage for one change | A single change never gets a Stage; add a brief only when a trigger fires |
| Using `Fast Track` for a behavior change | If behavior or contract changes, use a light-change |
| Creating a change with no link to a delivery | Read the Stage brief and map the acceptance condition, or record why the change is standalone |
| Treating `openspec status` as approval | It reports artifacts/tasks, not acceptance |
| Naming an owner, reviewer, or approver in a generated document | Name the change that owns a path or capability; people are not part of the model |
| Re-adding a status file or generated status block | State is OpenSpec task checkboxes plus the brief's confirmation record |
| Deleting an assertion or broadening a skip to pass a check | Fix the cause; never weaken the check |
| Running a red-line operation as L1 | Production, real data, public exposure, auth changes, `GRANT`/`REVOKE`, new infrastructure, and irreversible operations always stop for confirmation |
| Putting a deletion and a creation in one change | Split them; a deletion-only change uses a `*-cleanup` name |
| Bulk-creating Stage 2–10 | Create only the current brief, when a trigger fires, and one first change |
| Copying a historical template tree | Use `openspec new change` + `openspec instructions` |
| Marking real-data acceptance conditions passed from a unit test | Mark them not passed until real evidence exists |
