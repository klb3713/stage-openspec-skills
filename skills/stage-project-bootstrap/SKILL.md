---
name: stage-project-bootstrap
description: Audit and repair an existing, already-governed Stage + OpenSpec repository so Stage documents, OpenSpec, agent rules and commands agree. Use when governance exists but is stale or inconsistent, deprecated OpenSpec workflows are still referenced, or docs/commands have drifted. Do not use to create a new governance layer (use stage-openspec-init) or for ordinary feature implementation. 中文触发：审计或修复已有 Stage 与 OpenSpec 治理、清理旧模板或脚本引用、对齐文档命令和状态。
---

# Project Bootstrap

## Overview

Audit the repository first, then propose a minimal repair diff. This skill repairs an existing governance layer; it does not create a new Stage/OpenSpec skeleton, implement business features, approve a Stage, or replace repository rules. If the repository has no coherent governance layer, stop and hand off to `stage-openspec-init`.

## Language policy

- Reply in the language the user writes in. If the user writes Chinese, reply in Chinese.
- Write generated repository documents in the project's primary language (see `openspec/config.yaml`). For a Chinese project, audit reports, repair diffs, and `AGENTS.md`/`RUNBOOK.md` prose are normally Chinese.
- Keep OpenSpec structural headings, `SHALL`/`MUST`, CLI commands, file paths, and code identifiers in English.
- Do not translate skill names, command names, or file paths.

## Guardrails

- Read the repository rules before changing anything: `AGENTS.md`, `CLAUDE.md`, `docs/workflow/RUNBOOK.md`, `docs/architecture.md`, Stage briefs, `docs/stages/<stage>/status.json`, `openspec/config.yaml`.
- Treat `AGENTS.md` and archived OpenSpec specs as the rule source. This skill is an operator, not a second source of truth.
- If `AGENTS.md`, `docs/workflow/RUNBOOK.md`, or `openspec/config.yaml` are absent, do not create them here; hand off to `stage-openspec-init`. A light profile that intentionally has no Stage briefs is not a missing governance layer.
- Do not overwrite existing user work. Check `git status`; if unrelated changes exist, stop and report them.
- Do not read, copy or write secrets, `.env` values, tokens, real customer data or unredacted samples.
- Do not run Docker, databases, Workers, deployments or production commands. If `scripts/governance/check_env_level.py` exists, classify with it first; a red line is always L2 and stops for confirmation.
- Do not auto-commit, auto-archive, auto-approve a Stage, or claim production readiness.
- Use the official OpenSpec CLI; never recreate `openspec/templates/` or a local wrapper script.
- Do not install or upgrade Node.js/OpenSpec. If `openspec` is missing or not 2.1.0, stop and point to `../stage-openspec-init/references/toolchain.md`.
- Stage state has one source: `docs/stages/<stage>/status.json`. Never hand-edit a generated status block and never add a second status list; fix the source, then run `python3 scripts/governance/generate_status_docs.py --stage <stage> --sync`.
- Do not reintroduce owner, reviewer, signer, deadline, SLA, WIP-limit, CI-run-id or authorization-envelope requirements. If the repository still has them, report them as drift and remove them after confirmation.

## Workflow

### 1. Read the current state

Read, in order:

1. `AGENTS.md` and `CLAUDE.md`
2. `docs/workflow/RUNBOOK.md`
3. `docs/architecture.md` (target design, not implemented state)
4. `docs/stages/*.md`
5. `docs/stages/<stage>/status.json` and the status blocks in its `generated_targets`
6. `scripts/governance/` and `docs/workflow/templates/`, when present
7. `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/`
8. `README.md`, build/test configuration, `git status --short --branch`, and `openspec --version`.

### 2. Audit

Check and report:

- Project identity: real project name, domain, current implementation state, and target design path.
- Rule consistency: AGENTS/CLAUDE/RUNBOOK/README links and commands agree; no `{project-name}` placeholders.
- Solo posture: no rule or template asks for an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope; human confirmation appears only at `G0` and `E`.
- OpenSpec: `openspec --version` is 2.1.0; config schema and context exist; `openspec list --specs` and `openspec status --change` are coherent; no deprecated template-copy flow.
- Stage coverage: if the project uses the Stage layer, a Stage 0 baseline and current Stage brief exist with scope, AC, out-of-scope, exit conditions and open decisions; a light profile may intentionally omit Stage docs.
- Stage status source: for each Stage that keeps status, `docs/stages/<stage>/status.json` exists, `schema_version` is `stage-status.v1`, `stage` equals the directory name, every `generated_targets` file has exactly one marker pair, and the block matches the source byte for byte (`verify_stage_status.py --stage <stage> --check-docs`). A hand-written status block or a second status list is drift.
- Evidence baseline: `evidence_baseline.commit_sha` is bound to a real commit and `clean_tree` matches `git status --porcelain`; `ci_run_id` is optional and must not be invented.
- Governance scripts: when the profile includes them, `scripts/governance/` has the four scripts, each `--self-test` passes, and `run_all.py --stage <stage>` reports zero repository errors.
- Environment classification: L1/L2 rules are documented and `check_env_level.py` is the mechanical judge; red lines (production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible) are L2.
- Change map: when the current Stage plans two or more changes, `docs/stages/stage-<N>-*-change-map.md` exists; its table names every planned change once, each row has a wave and `depends_on`, the graph matches the table, capability paths do not collide inside a wave, and every wave marked passed has a `pass` gate record in `status.json`. A single-change Stage that defers dependencies to the brief is not a defect.
- Traceability: Stage AC map to change requirements/scenarios or are explicitly deferred.
- Upstream/downstream: an `UNSPECIFIED` upstream contract has a `successor_change`; no downstream Stage requires an upstream archive before starting.
- Deletion hygiene: a deletion-only change (`*-cleanup`) is separate from the creation change.
- Safety: no default Principal, `AUTH_DISABLED`, fake health/ready, synthetic data presented as real, or secret material.
- Repository hygiene: no stale paths, dead scripts, duplicate workflow documents, or undocumented generated files.

Output a compact table: `area | finding | severity | proposed action`.

### 3. Choose the smallest intervention

- If the repository already has a coherent workflow, do not rewrite it; report “no change” and list residual gaps.
- If the governance layer is missing (`AGENTS.md`, `RUNBOOK.md`, or `openspec/config.yaml`), stop and recommend `stage-openspec-init`; do not create it here. Missing Stage 0 alone is not a defect in a light-profile project.
- If `openspec` is missing or not 2.1.0, stop and hand off to `../stage-openspec-init/references/toolchain.md`; do not install it from this skill.
- If only links/commands are stale, fix those first.
- If status drifted, fix `docs/stages/<stage>/status.json` and regenerate the blocks; never patch a generated block.
- If Stage 0 or the current Stage brief exists but is stale, update it with evidence; do not rewrite history.
- If OpenSpec has an active change, do not create another just to fill the folder.
- Do not create future Stage documents in bulk.

### 4. Propose before writing

Present:

- the audit table;
- the exact files to modify/delete (never a new governance layer);
- what will not change;
- risks and open decisions;
- a dry-run summary.

Ask for confirmation before deleting files or overwriting non-generated content. Prefer additive edits.

### 5. Repair in dependency order

Repair only artifacts that already exist; if an item is missing, do not create it here — hand off to `stage-openspec-init`.

1. `AGENTS.md`: stale identity, current state, links, Stage/change rules or commands; remove role, deadline, SLA, WIP or envelope requirements that contradict the solo posture.
2. `CLAUDE.md`: stale pointer; keep it thin and do not duplicate rules.
3. `docs/workflow/RUNBOOK.md` and templates: stale lifecycle, gates, commands or links.
4. `docs/stages/<stage>/status.json`: stale gates, deviations, deferred items, decisions or evidence baseline. Regenerate every block afterwards with `generate_status_docs.py --stage <stage> --sync`.
5. `docs/stages/stage-0-baseline.md`: stale facts or status drift.
6. Current Stage brief: stale scope, AC, evidence or open decisions.
7. Current Stage change map: stale membership, missing wave or `depends_on`, ownership collision, gate marked passed without a record in `status.json`. Add the row for an existing active change before creating a new one.
8. `openspec/config.yaml`: stale artifact rules or guidance.
9. Existing active change: missing/stale `traceability.md`, task status or artifact links; do not create a new change just to fill the folder.

`scripts/governance/` is repaired only when it already exists. If it is missing or a profile requires it, hand off to `stage-openspec-init`; do not copy scripts from this skill as a repair.

### 6. Verify

Run and record:

```bash
openspec validate --all --strict
openspec status --change <change-name>
git diff --check
```

When `scripts/governance/` exists, also run:

```bash
python3 scripts/governance/check_env_level.py --self-test
python3 scripts/governance/generate_status_docs.py --stage <stage> --sync
python3 scripts/governance/run_all.py --stage <stage>
python3 scripts/governance/verify_stage_status.py --stage <stage> --check-docs
```

Also check links, placeholders, deprecated references and leftover scripts. Do not report success if validation fails; report the exact failure. A `--gate` run that fails only on `BASELINE_DIRTY_TREE` while the repair is uncommitted is expected; report it instead of hiding it.

### 7. Hand off

Return:

- what changed and why;
- evidence (commands/results), including `run_all.py` self-checks and repository error count when the governance scripts exist;
- what remains open;
- the next decision the user must make;
- if the governance layer is missing, the handoff to `stage-openspec-init`.

Stop before implementation unless the user explicitly authorizes it.
