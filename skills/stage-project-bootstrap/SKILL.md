---
name: stage-project-bootstrap
description: Audit and repair an existing, already-governed Stage + OpenSpec repository so Stage documents, OpenSpec, agent rules and commands agree, or migrate an older status-file and wave-gate layer to the lazy Stage-lite model. Use when governance exists but is stale or inconsistent, deprecated OpenSpec workflows are still referenced, or docs/commands have drifted. Do not use to create a new governance layer (use stage-openspec-init) or for ordinary feature implementation. 中文触发：审计或修复已有 Stage 与 OpenSpec 治理、清理旧模板或脚本引用、对齐文档命令和状态、把旧的状态文件与波次门迁移成懒加载 Stage-lite。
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

- Read the repository rules before changing anything: `AGENTS.md`, `CLAUDE.md`, `docs/workflow/RUNBOOK.md`, `docs/architecture.md`, Stage briefs, `openspec/config.yaml`.
- Treat `AGENTS.md` and archived OpenSpec specs as the rule source. This skill is an operator, not a second source of truth.
- If `AGENTS.md`, `docs/workflow/RUNBOOK.md`, or `openspec/config.yaml` are absent, do not create them here; hand off to `stage-openspec-init`. A lite profile that intentionally has no Stage briefs is not a missing governance layer.
- Do not overwrite existing user work. Check `git status`; if unrelated changes exist, stop and report them.
- Do not read, copy or write secrets, `.env` values, tokens, real customer data or unredacted samples.
- Do not run Docker, databases, Workers, deployments or production commands. If `scripts/governance/check_env_level.py` exists, classify with it first; a red line is always L2 and stops for confirmation.
- Do not auto-commit, auto-archive, auto-approve a Stage, or claim production readiness.
- Use the official OpenSpec CLI; never recreate `openspec/templates/` or a local wrapper script.
- Do not install or upgrade Node.js/OpenSpec. If `openspec` is missing, stop and point to `../stage-openspec-init/references/toolchain.md`. If the version is not 2.1.0, record the actual version and continue as long as the commands behave as documented.
- Do not reintroduce owner, reviewer, signer, deadline, SLA, WIP-limit, CI-run-id or authorization-envelope requirements. If the repository still has them, report them as drift and remove them after confirmation.
- Deleting files (status sources, generated blocks, traceability matrices, gate scripts) requires explicit confirmation and a diff summary. Never silently drop an open decision or an unverified acceptance condition while migrating.

## Workflow

### 1. Read the current state

Read, in order:

1. `AGENTS.md` and `CLAUDE.md`
2. `docs/workflow/RUNBOOK.md`
3. `docs/architecture.md` (target design, not implemented state)
4. `docs/stages/*.md`
5. `scripts/governance/` and `docs/workflow/templates/`, when present
6. `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/`
7. `README.md`, build/test configuration, `git status --short --branch`, and `openspec --version`.

### 2. Audit

Check and report:

- Project identity: real project name, domain, current implementation state, and target design path.
- Rule consistency: AGENTS/CLAUDE/RUNBOOK/README links and commands agree; no `{project-name}` placeholders.
- Lanes: the repository documents Fast Track, light-change and Stage-lite, and confirmations are triggered by risk, not by lane.
- Lazy triggers: Stage documents exist only when a trigger fired; a single-change delivery has no brief; a change map exists only for overlap or parallelism.
- Legacy governance: any `status.json`, `STATUS.GENERATED` marker block, traceability matrix, wave gate, or status/gate script is listed as a migration candidate, never auto-deleted.
- Solo posture: no rule or template asks for an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope.
- OpenSpec: version recorded; config schema and context exist; `openspec list --specs` and `openspec status --change` are coherent; no deprecated template-copy flow.
- Environment classification: L1/L2 rules are documented and `check_env_level.py` is the mechanical judge; red lines (production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible) are L2.
- Deletion hygiene: a deletion-only change (`*-cleanup`) is separate from the creation change.
- Safety: no default Principal, `AUTH_DISABLED`, fake health/ready, synthetic data presented as real, or secret material.
- Repository hygiene: no stale paths, dead scripts, duplicate workflow documents, or undocumented generated files.

Output a compact table: `area | finding | severity | proposed action`.

### 3. Choose the smallest intervention

- If the repository already has a coherent workflow, do not rewrite it; report "no change" and list residual gaps.
- If the governance layer is missing (`AGENTS.md`, `RUNBOOK.md`, or `openspec/config.yaml`), stop and recommend `stage-openspec-init`; do not create it here. Missing Stage documents alone is not a defect.
- If `openspec` is missing, stop and hand off to `../stage-openspec-init/references/toolchain.md`; do not install it from this skill.
- If only links/commands are stale, fix those first.
- If a Stage brief is stale, update it with evidence; do not rewrite history.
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

1. `AGENTS.md`: stale identity, links, lane rules or commands; remove role, deadline, SLA, WIP or envelope requirements that contradict the solo posture.
2. `CLAUDE.md`: stale pointer; keep it thin and do not duplicate rules.
3. `docs/workflow/RUNBOOK.md` and templates: stale lifecycle, confirmations, commands or links.
4. Current Stage brief: stale scope, AC, evidence or open decisions; keep it to one page.
5. Current Stage change map: stale membership, missing `depends_on`, ownership collision. Add the row for an existing active change before creating a new one.
6. `openspec/config.yaml`: stale artifact rules or guidance.
7. Existing active change: stale task status or artifact links; do not create a new change just to fill the folder.

`scripts/governance/` is repaired only when it already exists. If it is missing, hand off to `stage-openspec-init`; do not copy scripts from this skill as a repair.

### 6. Migrating an older governance layer

When the audit finds status files, generated status blocks, traceability matrices or gate scripts, migrate in this order and show the diff before each deletion:

1. **Inventory**: `docs/stages/<stage>/status.json`, every `<!-- BEGIN STATUS.GENERATED … -->` block, `docs/workflow/templates/traceability.md` and `upstream-contract-freeze.md`, `scripts/governance/{generate_status_docs.py,verify_stage_status.py,run_all.py}`, wave and per-wave gate sections in change maps, per-change `evidence/` folders.
2. **Fold state into the brief**: `state` → the confirmation record; `gates` → the G0/E lines; `deviations`, `deferred`, `decisions`, undecided `upstream_contracts` → §5 open decisions, each naming the change that will settle it; `changes` archive status → OpenSpec itself; `evidence_baseline` → dropped.
3. **Fold traceability into the AC table**: every AC row gets its carrying change and its evidence; an AC without evidence stays `planned` or `not passed`, never `verified`.
4. **Compress the change map**: keep the change list with `depends_on`, owned directories, archive order and shared-file owners; delete waves, per-wave gates, diagrams, agent prompt packs and plan changelogs. If nothing overlaps and nothing runs in parallel, delete the map and keep the brief's change list.
5. **Delete** the status files, the marker blocks and their content, the traceability matrices, the contract-freeze template and the three scripts; keep `check_env_level.py` and its README.
6. **Update references** in `AGENTS.md`, `RUNBOOK.md`, `README.md`, `openspec/config.yaml` and any active change, then run `openspec validate --all --strict`.
7. **Report** what was removed, which open decisions remain, and which acceptance conditions are still unverified.

An active, unarchived change keeps its artifacts; remove its `traceability.md` only after its AC rows live in the brief.

### 7. Verify

Run and record:

```bash
openspec validate --all --strict
openspec status --change <change-name>
git diff --check
python3 scripts/governance/check_env_level.py --self-test
grep -RIn --exclude-dir=.git --exclude-dir=node_modules -e 'STATUS.GENERATED' -e 'status.json' -e 'run_all.py' -e 'verify_stage_status' -e 'generate_status_docs' -e 'traceability' AGENTS.md CLAUDE.md README.md docs openspec scripts 2>/dev/null || true
```

The last command must return nothing after a migration. Also check links, placeholders and deprecated references. Do not report success if validation fails; report the exact failure.

### 8. Hand off

Return:

- what changed and why;
- evidence (commands/results);
- what remains open;
- the next decision the user must make;
- if the governance layer is missing, the handoff to `stage-openspec-init`.

Stop before implementation unless the user explicitly authorizes it.
