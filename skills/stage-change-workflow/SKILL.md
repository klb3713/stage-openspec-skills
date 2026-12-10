---
name: stage-change-workflow
description: Run repository work through the lightest lane that fits (Fast Track, light-change, or a Stage-lite brief) and produce only that lane's artifacts. Use when starting or continuing a feature, behavior-changing bug fix, OpenSpec change, archive preparation, or delivery exit review. Also use when the user asks whether work should be a Stage, a change, or Fast Track. Never archives, declares a delivery exited, or crosses a red line without explicit user authorization. 中文触发：判断 Stage/change/Fast Track、创建或继续 change、准备归档、阶段退出、这个改动要不要建 Stage。
---

# Stage Change Workflow

## Overview

Pick the lightest lane that fits, create only that lane's artifacts, and stop only where risk requires it. Stage documents are created on demand, never by default. Artifacts exist to give the next session's agent the context it needs, not to satisfy a process: delete a section that would be empty instead of writing `N/A`. Read the repository rules first; this skill does not replace them.

## Language policy

- Reply in the language the user writes in. If the user writes Chinese, reply in Chinese.
- Write generated repository documents in the project's primary language (see `openspec/config.yaml`). For a Chinese project, change proposals, task notes, reports, and brief prose are normally Chinese.
- Keep OpenSpec structural headings, `SHALL`/`MUST`, CLI commands, file paths, and code identifiers in English.
- Do not translate skill names, command names, or file paths.

## Lanes

| Lane | Use when | Artifacts | Stops |
| --- | --- | --- | --- |
| Fast Track | No observable behavior change: style, docs, config, behavior-preserving bug fix | normal commit + verification | none |
| light-change (default for behavior change) | One capability, one behavior boundary, no overlapping in-flight change, no new security/data boundary | `proposal.md` + delta spec (or `skip_specs: true`) + `tasks.md`; `design.md` only when needed | archive confirmation |
| Stage-lite | The delivery needs two or more changes for one outcome, crosses a domain or capability boundary, adds a security/data/public-API boundary, or spans sessions | one-page Stage brief + light-change artifacts per change; a mini change map only on overlap or parallelism | G0 (brief) and E (exit) |

A single change never needs a Stage. When no Stage-lite trigger fires, do not create a brief, a change map, a status file, or a traceability matrix. Starting light and adding a brief later costs nothing; the reverse costs rework.

If the request touches auth, authorization, public API, data semantics, schema migration, or a security boundary, prefer a change over Fast Track and say so. Do not silently expand scope.

## Lazy triggers

Create a Stage-lite brief only when at least one of these holds:

- the outcome needs two or more changes;
- the work crosses a domain or capability boundary, or introduces a new security, data, or public-API boundary;
- the work spans sessions or weeks, so scope and acceptance no longer fit in one conversation;
- the user asks for a Stage.

Boundary test: a new endpoint inside an existing capability that keeps the current auth, data semantics and external contract is not a new security, data or public-API boundary. A new externally consumed contract, a new auth or authorization path, new data semantics, or a schema migration is. If it is still unclear, stay in the lighter lane and record the question in `proposal.md`.

Create a mini change map only when at least one of these holds:

- two in-flight changes write the same directory or the same capability;
- changes run in parallel (several agents or worktrees);
- one change must wait for another.

Without a map, the standing rule is enough: changes that write the same capability archive one at a time, with `openspec validate <change-name> --strict` between them.

## Confirmations

Confirmation is triggered by risk, not by lane. Everything else runs without stopping.

| Trigger | What to do |
| --- | --- |
| Red line: production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible | Stop every time. Classify with `python3 scripts/governance/check_env_level.py` first; the script never authorizes anything. |
| Scope, acceptance condition, or lane changes after the plan was confirmed | Stop and re-confirm. |
| Stage-lite start (G0) | Present the one-page brief and wait. |
| Stage-lite exit (E) | Present the acceptance table with evidence and wait. |
| Archive | Ask once before `openspec archive`, unless the user's request already said to implement and archive. |

The user's request is the plan confirmation when it already asks for the implementation ("实现 X", "fix Y"). When the request was only to plan, investigate, or review, present the plan and wait: artifacts existing is not authorization to implement.

Never auto-approve a design, never declare a delivery exited by yourself, never fake auth, coordinates, thresholds, upstream success, test results, or real-data evidence, and never claim production readiness. Do not start services, Docker, databases, or production operations without explicit confirmation.

## Read before acting

Always read `AGENTS.md`, the lanes and confirmation sections of `docs/workflow/RUNBOOK.md`, and run:

```bash
git status --short --branch
openspec --version
openspec list
```

Read only what the lane needs: `docs/architecture.md` for cross-boundary work, `openspec/specs/<capability>/spec.md` for existing behavior, the Stage brief and mini change map for Stage-lite, `openspec list --specs` when adding a capability.

If `openspec` is missing, stop and point to `../stage-openspec-init/references/toolchain.md`; never install or upgrade it from this skill. If the version is not the pinned 2.1.0, report the actual version and continue as long as the commands below behave as documented; stop only when a command's output contradicts this workflow.

Never recreate `openspec/templates/` or a local OpenSpec wrapper script. Do not ask for or record an owner, reviewer, signer, deadline, SLA, WIP limit, or CI run id.

## Workflow

### 1. Classify

Choose the smallest lane that fits and say why in one line. If the user prefers another lane, switch; no artifact is lost.

#### Correcting an archived change or an exited delivery

| Situation | Route |
| --- | --- |
| The acceptance condition is still right; the implementation is wrong | Correction change; use `skip_specs: true` when the capability spec already states the behavior |
| The acceptance condition is wrong, incomplete, or unsafe | Confirm the contract change with the user first, then a change with delta specs |
| The request is new behavior | Ordinary light-change |
| Only docs, commands, or templates drifted | `stage-project-bootstrap` repair, or Fast Track |

Correction rules: record `Origin: delivery / AC / change / commit` in `proposal.md`; add a failing regression test before the fix; do not rewrite archived artifacts or make an old exit look correct in hindsight; when old exit evidence no longer holds, say so in the brief instead of editing history.

### 2. Create the change

Name the directory before creating it. OpenSpec does not validate names, so the convention is applied here:

| Change type | Directory name | Example |
| --- | --- | --- |
| Capability/behavior change | `<domain>-<object>`, kebab-case | `quality-item-catalog` |
| Support change that creates no capability (environment, tooling, governance) | `<domain>-<purpose>` | `dev-environment-bootstrap` |
| Deletion-only change (removes behavior, data, routes, or files) | `<domain>-<object>-cleanup`, separate from the creation change | `legacy-export-cleanup` |

- The name describes the behavior boundary, not implementation details, class names, file paths, or AC IDs.
- Never rename an existing change directory to enforce this convention; that breaks every reference.
- The change name and the capability name may match or differ; state the mapping in `proposal.md`.

```bash
openspec new change <change-name>
openspec instructions proposal --change <change-name>
```

Every change, in every lane, produces the same small set:

1. `proposal.md`: five lines are enough — what changes, what is out of scope, key constraints, one verifiable acceptance sentence, capability. Add why-now and impact only when they are not obvious. OpenSpec 2.1.0 does not validate proposal sections, so the template headings are optional. One page or less.
2. `specs/<capability>/spec.md`: `## ADDED/MODIFIED/REMOVED Requirements`; each requirement uses SHALL/MUST and has at least one WHEN/THEN scenario. Use `skip_specs: true` with a reason when the main spec already states the behavior.
3. `tasks.md`: independently verifiable checkbox tasks in dependency order, each stating its verification; five or fewer tasks go under a single `##` group as `- [ ] 1.1 …`. No owner, deadline, or SLA columns.
4. `design.md`: only for cross-cutting, data, interface, dependency, or migration decisions. Record alternatives, trade-offs, risks, migration/rollback.

Not produced: traceability matrices, status files, wave gates, or per-change evidence folders (unless a real-data acceptance condition needs one). For Stage-lite, the brief's acceptance table carries the link from AC to change to evidence.

Keep requirements behavioral. Do not put class names, file paths, internal algorithms, or AC IDs into permanent capability names.

### 3. Plan check

State in a few lines: lane and why, artifacts created, what is out of scope, open questions, validation result. Continue immediately when the request already authorized implementation; wait when the request was to plan, or when the plan changes scope or acceptance conditions.

### 4. Implement

- implement in task dependency order;
- update task checkboxes only after verification;
- cover success, invalid input, and key rejection paths;
- keep real data, synthetic fixtures, and local tests separate;
- do not delete assertions or broaden skips to make a check pass;
- when a mini change map exists, write only the directories it assigns to this change and hand shared-file edits to the owning change;
- if implementation reveals a spec conflict, stop the affected part and revise the spec before continuing.

### 5. Archive

```bash
openspec validate <change-name> --strict
openspec status --change <change-name>
```

Validate only the change being archived, so the gate tracks work in flight rather than repository history. Reserve `openspec validate --all --strict` for Stage-lite exit and periodic full checks.

Check:

- every task is complete, or explicitly deferred with a reason;
- evidence is real command output; real-data acceptance conditions are evidenced or marked not passed;
- main spec updates are consistent;
- for Stage-lite, the brief's acceptance row for this change has evidence;
- when another change writes the same capability, it is already archived, or this one waits.

Then ask once, unless already authorized, and run:

```bash
openspec archive <change-name>
```

Archiving a change is not delivery exit.

### 6. Stage-lite exit

Only when a brief exists. Exit needs three things:

1. every required change is archived;
2. every acceptance condition in the brief has evidence or is marked `not passed`;
3. the user confirms.

Run `openspec validate --all --strict` once here, so the full spec set is checked before the delivery closes. This is the only routine full-tree validation; archive itself validates the single change.

Record one line in the brief (`E: confirmed <date>`). Do not create a Stage report unless the user asks for one.

### 7. Output format

Return:

```text
Lane: fast-track | light-change | stage-lite
Why: ...
Artifacts: ...
Validation: openspec validate <change-name> --strict → pass | fail
Verified: ...
Not verified: ...
Open decisions: ...
Next action: ...
```

Be explicit about what is not verified. Never turn a plan, a passing unit test, or a synthetic fixture into a production claim.
