# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
semantic versioning for skill contracts.

## [Unreleased]

### Added

- Three lanes instead of two levels: **Fast Track** (no observable behavior
  change), **light-change** (the default for a behavior change: `proposal.md`, a
  delta spec or `skip_specs: true`, `tasks.md`, and `design.md` only when
  needed), and **Stage-lite** (a one-page brief plus light-change artifacts per
  change). A single change never gets a Stage.
- Lazy triggers for the Stage layer. A brief is created only when an outcome
  needs two or more changes, crosses a domain or capability boundary or adds a
  new security, data or public-API boundary, spans sessions, or the user asks for
  one. A mini change map is created only when two in-flight changes write the
  same directory or capability, when changes run in parallel, or when one change
  must wait for another.
- Risk-triggered confirmations: red lines always stop, a changed scope,
  acceptance condition or lane is re-confirmed, Stage-lite still confirms G0 and
  E, and archive is confirmed once unless the request already asked to implement
  and archive. A request that asks for implementation is the plan confirmation; a
  request to plan, investigate or review is not.
- A "Migrating an older governance layer" section in
  `skills/stage-project-bootstrap/SKILL.md` that folds an older status file,
  generated status block, traceability matrix, wave-gated change map and gate
  scripts into the lazy Stage-lite model, with a diff and an explicit
  confirmation before every deletion.
- One governance script asset, `assets/governance/check_env_level.py` with its
  `README.md`, copied into a target repository as `scripts/governance/`: it
  classifies an operation as L1 or L2 from the command, environment, target and
  data.
- A mini change map template and matching guidance for deliveries whose changes
  overlap or run in parallel: one table owns `depends_on`, the change that owns
  each directory and capability, and archive order. The map stays a repository
  planning document; OpenSpec artifact dependencies remain per-change.
- A shared language policy and Chinese trigger phrases in all three skills, plus
  a Chinese glossary, so Chinese requests route correctly while generated project
  documents follow the project language.
- Correction routing in `stage-change-workflow` for an archived change or an
  exited delivery: a wrong implementation becomes a correction change (with
  `skip_specs: true` when the capability spec already states the behavior), a
  wrong or unsafe acceptance condition is re-confirmed before a delta-spec
  change, new behavior is an ordinary light-change, and doc, command or template
  drift goes to `stage-project-bootstrap` or Fast Track. Corrections record
  `Origin: delivery / AC / change / commit` in `proposal.md` and never rewrite
  archived artifacts.
- A change directory naming convention in `stage-change-workflow` and the RUNBOOK
  template: capability and behavior changes use `<domain>-<object>`, support
  changes that create no capability use `<domain>-<purpose>`, and deletion-only
  changes use `<domain>-<object>-cleanup`. Existing directories are never
  renamed to fit the convention.

### Changed

- The default profile is now the solo developer profile: one developer, no named
  owner, reviewer, approver, or signer. Confirmation is no longer "twice per
  Stage": it is triggered by risk, and everything else runs without stopping.
- The profiles are now `lite` (default) and `heavy` (an explicit Stage layer for
  security, compliance, or production infrastructure). The former
  `light` / `standard` / `heavy` names are gone. Both profiles describe only how
  much governance is generated, and neither generates a status layer.
- Red lines are always L2 and always stop for confirmation: production or
  pre-production, real data or real credentials, public exposure, disabling
  authentication, `GRANT`/`REVOKE`, new infrastructure, and irreversible
  operations. Development or test plus synthetic data and no red line is L1 and
  runs without asking.
- The toolchain is pinned but tolerant: OpenSpec 2.1.0 and Node.js >= 22.20.0 are
  pinned for installs, a missing `openspec` stops the flow, and any other
  installed version is reported and work continues as long as the commands behave
  as documented. The skills never install or upgrade anything themselves.
- `stage-change-workflow` now reports in a fixed shape: `Lane`, `Why`,
  `Artifacts`, `Validation`, `Verified`, `Not verified`, `Open decisions`,
  `Next action`.
- In a change map, "owner" now means the change that owns a path or capability,
  never a person.
- A deletion-only change and a creation change must not share one change
  (`*-cleanup`), and a downstream delivery must not require an upstream change to
  be archived before it can start. An undecided upstream contract is an open
  decision in the brief that names the change which will settle it.
- Changed the generated documentation directory from `doc/` to `docs/` across
  `stage-openspec-init` templates, skill instructions, and reference docs.
- Renamed `project-bootstrap` to `stage-project-bootstrap` to make its Stage
  layer role explicit. The skill contract is unchanged.

### Removed

- The Stage status source and its generator: `docs/stages/<stage>/status.json`
  (schema `stage-status.v1`), the `<!-- BEGIN STATUS.GENERATED (<stage>) -->`
  status block, and the `stage-status.template.json` asset. A change's state is
  OpenSpec task checkboxes and `openspec status --change <name>`; a delivery's
  state is the brief's change list, acceptance table and confirmation record.
- Traceability matrices (`traceability.md`) and the
  `traceability.template.md` asset. Acceptance condition → change → evidence
  lives in the brief's acceptance table.
- Wave gates and per-wave recorded gates from the change map, and the wave
  admission step in `stage-change-workflow`.
- Per-change evidence folders, unless a real acceptance condition needs one for
  real-data evidence.
- The upstream contract freeze and its `UNSPECIFIED` / `successor_change` rule.
- The Stage 0 baseline asset and the `stage-0-baseline.md` document.
- These seven files:
  - `skills/stage-openspec-init/assets/stage-status.template.json`
  - `skills/stage-openspec-init/assets/stage-0-baseline.template.md`
  - `skills/stage-openspec-init/assets/traceability.template.md`
  - `skills/stage-openspec-init/assets/upstream-contract-freeze.template.md`
  - `skills/stage-openspec-init/assets/governance/generate_status_docs.py`
  - `skills/stage-openspec-init/assets/governance/verify_stage_status.py`
  - `skills/stage-openspec-init/assets/governance/run_all.py`
- Requirements for a named owner, reviewer, approver, or signer, including
  "wait for the project owner to review" draft gates and reviewer confirmation
  before archiving.
- Deadlines, SLA default actions, and WIP limits (maximum in-flight days,
  maximum open decisions, maximum parallel waves).
- The CI run id as evidence, and the signed development-environment
  authorization envelope.
- The rule that L1 service operations require an already-reviewed change.

Repositories that still carry any of the removed files migrate with the
"Migrating an older governance layer" section of
`skills/stage-project-bootstrap/SKILL.md`.

## [0.1.0] - 2026-11-19

### Added

- `stage-openspec-init`: create a minimal Stage + OpenSpec governance skeleton
  for new or ungoverned repositories.
- `project-bootstrap`: audit and minimally repair an existing governance layer.
- `stage-change-workflow`: classify Stage/change/Fast Track work and run the
  planning, implementation, and archive gates.
- Toolchain detection and approval-gated OpenSpec installation guidance
  (OpenSpec 2.1.0, Node.js >= 22.20.0).
- Stage, change, traceability, and OpenSpec configuration templates.
- Dependency-free skill validation script and GitHub Actions workflow.
- English and Chinese READMEs, design notes, walkthrough, and MIT license.
