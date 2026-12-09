# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
semantic versioning for skill contracts.

## [Unreleased]

### Added

- A single Stage status source: `docs/stages/<stage>/status.json` (schema
  `stage-status.v1`), a `stage-status.template.json` asset, and a generated
  status block injected between `<!-- BEGIN STATUS.GENERATED (<stage>) -->` and
  `<!-- END STATUS.GENERATED (<stage>) -->` into the files listed in
  `generated_targets`.
- Governance scripts under `assets/governance/`, copied into a target repository
  as `scripts/governance/`: `check_env_level.py` (mechanical L1/L2
  classification), `generate_status_docs.py` (regenerate the status source and
  inject the status block with `--sync`), `verify_stage_status.py` (fail when a
  document and the status source disagree, with `--check-docs`), `run_all.py`
  (tool self-checks, repository verification, document regeneration and
  consistency re-check in one command), and a `README.md`.
- An `upstream-contract-freeze.template.md` asset for freezing an upstream
  contract; a contract with status `UNSPECIFIED` must name a `successor_change`.
- A change map template and matching Stage/change guidance for Stages that plan
  two or more changes: one table owns `depends_on`, wave membership, directory
  and capability owners, and archive order, with one recorded gate per wave.
  The map stays a repository planning document; OpenSpec artifact dependencies
  remain per-change.

### Changed

- The default profile is now the solo developer profile: one developer, no named
  owner, reviewer, approver, or signer. Human confirmation happens only twice
  per Stage, at the start (G0) and at exit (E); every other gate is a mechanical
  record written by the governance script. The evidence baseline is
  `evidence_baseline.commit_sha` plus a clean working tree.
- The profiles (`light` / `standard` / `heavy`) now describe only how much
  governance is generated; team size and approver/reviewer framing were dropped.
- Red lines are always L2 and always stop for confirmation: production or
  pre-production, real data or real credentials, public exposure, disabling
  authentication, `GRANT`/`REVOKE`, new infrastructure, and irreversible
  operations. Development or test plus synthetic data and no red line is L1 and
  runs without asking.
- In a change map, "owner" now means the change that owns a path or capability,
  never a person.
- A deletion-only change and a creation change must not share one change
  (`*-cleanup`), and a downstream Stage must not require an upstream change to
  be archived before it can start.
- Changed the generated documentation directory from `doc/` to `docs/` across
  `stage-openspec-init` templates, skill instructions, and reference docs.
- Renamed `project-bootstrap` to `stage-project-bootstrap` to make its Stage
  layer role explicit. The skill contract is unchanged.
- Added a shared language policy and Chinese trigger phrases to all three
  skills, plus a Chinese glossary, so Chinese requests route correctly while
  generated project documents follow the project language.
- Added cross-Stage correction routing and a checklist to
  `stage-change-workflow`, so defects in an exited Stage are handled as a
  correction change or a Stage amendment instead of rewriting history.
- Added a change directory naming convention to `stage-change-workflow` and
  the RUNBOOK template: behavior/capability changes use a behavior name with
  no Stage prefix; Stage ownership stays in the brief/traceability/roadmap.
- Wired the change map through the generated governance files: Stage brief
  section 4, AGENTS read order, RUNBOOK parallel-work rules, and
  `stage-change-workflow` wave admission and archive ordering.

### Removed

- Requirements for a named owner, reviewer, approver, or signer, including
  "wait for the project owner to review" draft gates and reviewer confirmation
  before archiving.
- Deadlines, SLA default actions, and WIP limits (maximum in-flight days,
  maximum open decisions, maximum parallel waves).
- The CI run id as evidence, and the signed development-environment
  authorization envelope.
- The rule that L1 service operations require an already-reviewed change.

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
