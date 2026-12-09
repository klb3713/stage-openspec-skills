---
name: stage-change-workflow
description: Guide repository work through the Stage/OpenSpec process and produce the required planning artifacts. Use when starting or continuing a feature, behavior-changing bug fix, Stage slice, OpenSpec change, traceability update, archive preparation, or Stage exit review. Also use when the user asks whether work should be a Stage, a change, or Fast Track. Never approves, archives or declares Stage exit without explicit user confirmation. 中文触发：判断 Stage/change/Fast Track、创建或继续 change、更新追溯矩阵、准备归档或阶段退出。
---

# Stage Change Workflow

## Overview

Decide the correct lane, create the required artifacts, enforce the two-level gates, and stop before unauthorized implementation or archive. Read repository rules first; this skill does not replace them.

## Language policy

- Reply in the language the user writes in. If the user writes Chinese, reply in Chinese.
- Write generated repository documents in the project's primary language (see `openspec/config.yaml`). For a Chinese project, change proposals, task notes, reports, and traceability prose are normally Chinese.
- Keep OpenSpec structural headings, `SHALL`/`MUST`, CLI commands, file paths, and code identifiers in English.
- Do not translate skill names, command names, or file paths.

## Guardrails

- Read `AGENTS.md`, `docs/workflow/RUNBOOK.md`, `docs/architecture.md`, the current Stage brief, `docs/stages/<stage>/status.json` and `openspec/config.yaml` before acting.
- Use the official CLI: `openspec new change`, `openspec instructions`, `openspec validate`, `openspec archive`.
- For Stage/change lanes, verify `openspec --version` is 2.1.0 before planning. If it is missing or different, stop and point to `../stage-openspec-init/references/toolchain.md`; do not install or upgrade it from this skill.
- Never recreate `openspec/templates/` or use the removed `scripts/openspec.sh`.
- Never auto-approve a design, archive a change, mark a Stage complete, or claim production readiness.
- Never fake auth, coordinates, thresholds, upstream success, test results or real-data evidence.
- Do not start services, Docker, databases or production operations without explicit confirmation. Classify with `python3 scripts/governance/check_env_level.py` first; a red line (production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible) is always L2 and always stops for confirmation.
- Do not edit code while the change is still in planning unless the user separately authorizes implementation.
- Stage state has one source: `docs/stages/<stage>/status.json`. Regenerate document status blocks with `python3 scripts/governance/generate_status_docs.py --stage <stage> --sync`; never hand-edit a block and never keep a second status list.
- Do not ask for or record an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope. Human confirmation happens twice per Stage: `G0` (start) and `E` (exit); wave gates are mechanical records.
- When the current Stage plans two or more changes, read its change map before planning or implementing. A change from a later wave waits until the previous wave has a `pass` record in `status.json`.
- Respect directory and capability ownership from the map: "owner" means the owning change, not a person. Editing another change's directory or a shared file directly is a gate failure, not a shortcut.

## Workflow

### 1. Classify the request

| Lane | Use when | Output |
|---|---|---|
| Stage | New module/capability, cross-domain work, new security/data boundary, multi-change delivery, resource/environment approval | Stage brief + change map |
| OpenSpec change | Behavior change within an existing capability; new feature slice; behavior-changing bug | proposal + delta specs + design/tasks |
| Fast Track | Behavior-preserving bug, style, config or docs; no API/permission/data semantics change | normal commit + verification |

If the request touches auth, authorization, public API, data semantics, schema migration, security boundary or an approved Stage contract, prefer a change and ask the user to confirm it. Do not silently expand scope.

#### Cross-Stage corrections

When a later Stage finds a defect in an earlier, already-exited Stage, classify it before editing anything:

| Situation | Route | Reopen the old Stage? |
|---|---|---|
| The original AC is still correct; the implementation is wrong | Correction change; use `skip_specs: true` when the capability spec already states the behavior | No |
| The original AC is wrong, incomplete, or unsafe | Stage amendment/correction brief confirmed by the user, then a change with delta specs | Yes, or mark it corrective |
| The request is new behavior | Ordinary change under the current/next Stage | No |
| Only docs, commands, or status drifted | `stage-project-bootstrap` repair or Fast Track | No |
| The old exit evidence is invalid | Downgrade the Stage status, create a corrective plan, and re-run the exit gate | Yes |

Correction rules:

- Record `Origin: Stage X / AC / change / commit` in `proposal.md`.
- Analyze impact on the current and later Stages; block dependent work if the defect invalidates its assumptions.
- Add a failing regression test before the fix; verify the old AC plus the regression.
- Do not rewrite archived change artifacts or make the old Stage report look correct in hindsight.
- Keep `exited` only when the original exit evidence remains valid; otherwise update the roadmap and report the downgrade.
- If the original AC is invalid, stop and get explicit user confirmation before changing the contract.

Correction checklist:

- [ ] Origin Stage/AC/change/commit recorded.
- [ ] Impact on current and later Stages analyzed.
- [ ] Correction change vs Stage amendment chosen and confirmed by the user.
- [ ] Regression test failed before the fix.
- [ ] Delta spec or `skip_specs: true` justified.
- [ ] Traceability maps the origin AC to new evidence.
- [ ] Correction report and roadmap post-exit note prepared.
- [ ] Old exit evidence revalidated, or Stage status downgraded.

### 2. Preflight

Run and read:

```bash
git status --short --branch
openspec --version
openspec list
openspec list --specs
python3 scripts/governance/check_env_level.py --self-test
```

Read the relevant Stage brief, change map (when the Stage has one), `docs/stages/<stage>/status.json`, the architecture section, current specs and any active change. Identify:

- the Stage AC this work contributes to;
- the capability that owns the behavior;
- what is explicitly out of scope;
- unresolved decisions that block implementation;
- the gate state and evidence baseline recorded for the current wave.

If the request conflicts with a confirmed Stage/AC, stop and surface the conflict before writing artifacts.

#### Wave admission

A change may start only when all of these hold:

- the change map has a row for it, with a `wave` and its `depends_on` names;
- every predecessor name either appears in `openspec list --archived --json`, or its wave has a `pass` gate record in `status.json`;
- its owned directories and capability path do not overlap another in-flight change;
- the wave's entry condition is recorded (first wave needs no gate; later waves need the previous gate's `pass`).

If the Stage plans two or more changes and the map is missing, create it from `docs/workflow/templates/change-map.md` before `openspec new change`; when the project has no local copy, adapt `../stage-openspec-init/assets/change-map.template.md`. Do not invent a second planning format for the project.

A gate is recorded in `docs/stages/<stage>/status.json` (`id`, `kind`, `state`, `evidence` with the commands and results), and its document block is regenerated with `generate_status_docs.py --stage <stage> --sync`. Machine gates are judged by `run_all.py --gate <id>`; only `G0` and `E` need human confirmation. No record means not passed.

If `openspec --version` is missing or not 2.1.0, stop before `openspec list` and point to `../stage-openspec-init/references/toolchain.md`; do not install or upgrade from this skill.

### 3. Create the change

Name the directory before creating it. OpenSpec does not validate names, so the convention must be applied here:

| Change type | Directory name | Example |
|---|---|---|
| Capability/behavior change | `<domain>-<object>`, kebab-case, **no Stage prefix** | `quality-item-catalog`, `remote-quality-execution` |
| Stage-only support change that creates no capability (environment, tooling, pure governance) | `stage-<n>-<purpose>` | `stage-1-dev-environment` |
| Deletion-only change (removes behavior, data, routes or files) | `<domain>-<object>-cleanup`, separate from the creation change | `legacy-export-cleanup` |

- The name describes the behavior boundary, not implementation details, class names, file paths, or AC IDs.
- Stage ownership is recorded in the Stage brief change map, `traceability.md`, and the roadmap — not encoded in the directory name. A prefix would become misleading after a cross-Stage correction.
- The change name and the capability name may match or differ; state the mapping in `proposal.md`/`traceability.md`.
- Never rename an existing change directory to enforce this convention; that breaks every reference. Apply it only to newly created changes.

```bash
openspec new change <change-name>
openspec instructions proposal --change <change-name>
```

Complete artifacts in order:

1. `proposal.md`: why now, what changes, out of scope, capabilities, impact. For a correction, include the origin Stage/AC/change/commit.
2. `specs/<capability>/spec.md`: `## ADDED/MODIFIED/REMOVED Requirements`; each requirement uses SHALL/MUST and has at least one WHEN/THEN scenario.
3. `design.md`: only when there are cross-cutting, data, interface, dependency or migration decisions. Record alternatives, trade-offs, risks, migration/rollback.
4. `tasks.md`: grouped, independently verifiable tasks; each states its verification. No owner, deadline or SLA columns.
5. `traceability.md`: Stage AC → requirement/scenario → planned evidence; mark everything unverified until evidence exists.

Keep requirements behavioral. Do not put class names, file paths, internal algorithms or Stage AC IDs into permanent capability names.

### 4. Confirmation gate

Before implementation, present:

- lane decision and rationale;
- Stage AC covered;
- artifacts created;
- open questions/decisions;
- what is not included;
- validation results.

Wait for explicit user confirmation. "Artifacts exist" is not authorization to implement. There is no reviewer or signer to collect: the user confirms `G0` (Stage start) once, and `E` (Stage exit) later.

### 5. Implementation gate

When authorized:

- implement in task dependency order, and only inside the directories the change map assigns to this change;
- update task checkboxes only after verification;
- cover success, invalid input and key rejection paths;
- keep real data, synthetic fixtures and local tests separate;
- do not delete assertions or broaden skips to pass a gate;
- send shared-file edits (dependency manifests, lockfiles, aggregate config, deploy manifests) to the change that owns them in the map instead of editing them here;
- when the wave gate passes, record the gate in `status.json` with the commands and results, regenerate the status block, and only then start the next wave.

If implementation reveals a spec conflict, stop the affected part and revise the spec before continuing.

### 6. Archive gate

Before archiving:

```bash
openspec validate --all --strict
openspec status --change <change-name>
python3 scripts/governance/run_all.py --stage <stage>
```

Check:

- every task is complete or explicitly deferred with a reason;
- traceability has evidence, not just links;
- real-data ACs are either evidenced or marked not passed;
- deviations and residual risks are recorded in `status.json`;
- for a correction, the correction report and roadmap post-exit note are ready;
- the change map's archive mode allows archiving now, and its recorded order puts this change next;
- two changes writing the same capability archive one at a time, with `openspec validate --all --strict` between them;
- main spec updates and document links are ready;
- `run_all.py --stage <stage>` reports all tool self-checks passing with zero repository errors, and `status.json` plus the generated blocks reflect this change (update, then `generate_status_docs.py --stage <stage> --sync`).

Then ask for confirmation before:

```bash
openspec archive <change-name>
```

After archiving, update `status.json` (change state, gates, evidence baseline) and regenerate the blocks. Archiving a change is not Stage exit. Stage exit still needs all required changes archived, Stage AC evidence, the Stage report, document sync and user confirmation.

### 7. Output format

Return:

```text
Lane: Stage | Change | Fast Track
Why: ...
Stage AC: ...
Artifacts: ...
Validation: ...
Governance: run_all.py self-checks <n>/n PASS, repository errors <n>
Open decisions: ...
Next action: ...
```

Be explicit about what is not verified. Never turn a plan, a passing unit test or a synthetic fixture into a production claim.
