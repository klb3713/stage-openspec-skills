---
name: stage-openspec-init
description: Establish a minimal Stage + OpenSpec governance skeleton for a new or ungoverned repository. Use when the user asks to initialize Stage/OpenSpec governance, create AGENTS/CLAUDE/RUNBOOK from scratch, or adopt governance in a repository that has no coherent Stage/OpenSpec layer. Do not use for ordinary feature implementation, daily change work, or repairing an already-governed repository (use stage-project-bootstrap). 中文触发：建立或初始化 Stage 与 OpenSpec 治理、从零生成 AGENTS/RUNBOOK、检测并安装 OpenSpec。
---

# Stage OpenSpec Init

## Overview

Install the operating system for a repository, not product code. The output is a small, reviewable governance skeleton: agent rules, one workflow runbook, OpenSpec configuration, one environment-classification script, and Stage documents only when a trigger fires. It must be honest about what is known, what is draft, and what is not delivered.

This skill is an operator. The generated repository files become the rule source; the skill itself is not a second source of truth.

## Language policy

- Reply in the language the user writes in. If the user writes Chinese, reply in Chinese.
- Write generated repository documents in the project's primary language (see `openspec/config.yaml`). For a Chinese project, Stage briefs, `AGENTS.md`, and `RUNBOOK.md` are normally Chinese.
- Keep OpenSpec structural headings, `SHALL`/`MUST`, CLI commands, file paths, and code identifiers in English.
- Do not translate skill names, command names, or file paths.

## When to use

Use for:

- a new repository created from a scaffold, with no Stage/OpenSpec layer;
- a repository with code but no `AGENTS.md`, `RUNBOOK.md`, or OpenSpec specs;
- a repository where old template-copy scripts and partial docs make the flow incoherent;
- the machine has no OpenSpec CLI;
- the user explicitly asks to "建立 Stage/OpenSpec 治理", "初始化流程", or "接入 OpenSpec".

Do not use for:

- adding a feature or fixing a bug (use `stage-change-workflow`);
- auditing or repairing a repository that already has a coherent governance layer (use `stage-project-bootstrap`);
- copying an existing scaffold (use `fullstack-project-init` first);
- approving a Stage, archiving a change, or claiming production readiness.

## Guardrails

- Read before writing: `AGENTS.md`, `CLAUDE.md`, `docs/workflow/RUNBOOK.md`, `docs/architecture.md`, `README.md`, `openspec/config.yaml`, existing Stage/change files, and `git status --short --branch`.
- Never overwrite user work. If unrelated changes exist, report them and ask before touching the tree.
- Never invent architecture, acceptance evidence, real data, credentials, thresholds, or test results. Unknowns become explicit open decisions.
- Never create `openspec/templates/`, a local wrapper script, or a copy-paste change-template flow. Use the official CLI only.
- Check the toolchain before initialization: use `references/toolchain.md`. Do not install or upgrade Node.js/OpenSpec, run `sudo`, use `latest`, or change the global npm prefix without explicit approval.
- If `openspec` is missing, pause and guide installation using the exact commands in `references/toolchain.md`; after installation, re-run detection before continuing. If the installed version is not 2.1.0, record the actual version, note the difference, and continue as long as the commands used behave as documented.
- Never auto-approve a Stage, auto-archive a change, auto-commit, start services, run Docker/databases, or touch production systems.
- Never read or write `.env` values, tokens, customer data, or unredacted samples.
- Generate Stage documents only when a trigger fires, and at most one first change when the user asks for it. Do not bulk-create future Stages.
- Write repository documents in the project's primary language. Keep OpenSpec structural headings and SHALL/MUST in English.
- Prefer additive edits. Deleting or replacing existing files requires explicit confirmation and a diff summary.

## Modes

| Mode | Use when | Default profile |
| --- | --- | --- |
| `new` | Empty repository or fresh scaffold; no coherent Stage/OpenSpec layer | lite |
| `adopt` | Existing code and partial docs; governance missing or contradictory | lite |

If the repository already has a coherent Stage/OpenSpec layer, stop and hand off to `stage-project-bootstrap` for audit/repair.

## Workflow

### 1. Preflight

Read `references/toolchain.md` first, then run its detection block. Do not continue until `openspec` is available, or the user explicitly accepts a documented fallback. If installation is needed, show the exact command and scope (global vs project-local), ask before running it, and re-check the version afterwards.

Run and read:

```bash
pwd
git status --short --branch
ls
node --version
npm --version
openspec --version
python3 --version
```

`python3` must be 3.9 or newer for the classification script (standard library only, no packages to install).

Check whether these exist and are coherent:

- `AGENTS.md`, `CLAUDE.md`, `README.md`;
- `docs/workflow/RUNBOOK.md` and `docs/workflow/templates/`;
- `docs/architecture.md`;
- `docs/stages/` and any Stage briefs;
- `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/`;
- build/test/lint configuration and the real commands.

If `openspec/` is absent, initialize it with the official CLI. Choose tool integration deliberately; `--tools none` is the safe default when the repository already has its own `AGENTS.md`/`CLAUDE.md`:

```bash
# Use the project's primary language code, such as en, zh, or ja.
openspec init --tools none --language <language-code>
```

If `openspec` was just initialized, its starter `config.yaml` may already exist. Replace or merge it with the template, preserving project-specific values. Do not pass an unsupported `--schema` flag; the schema is set in `openspec/config.yaml` and per change.

### 2. Interview

Ask in batches, not as an interrogation. Prefer concrete choices and sensible defaults. Stop if a high-risk decision is unknown; record it instead of guessing.

1. **Identity**: project name, one-sentence domain, primary users. Do not ask for an owner, reviewer or approver: the solo profile has no named roles.
2. **Truth sources**: existing architecture/design docs; if none, the 3–5 components and constraints the user already knows.
3. **Stack and commands**: install, dev, test, lint, build; what is real today.
4. **Risk profile**: prototype/internal tool, normal product, or security/compliance-heavy.
5. **First vertical slice** (only if the user already has one): one user-visible outcome that can be demonstrated end to end; explicit non-goals.
6. **Constraints**: auth/authorization, data classification, environments, forbidden operations, real-data policy.
7. **Language and shape**: document language; which profile fits; whether the first slice needs two or more changes, crosses a boundary, or will span sessions (those are the Stage-lite triggers). Do not ask for approval roles, deadlines or a maximum number of active changes.

### 3. Choose a profile

| Profile | Use when | Generated governance |
| --- | --- | --- |
| `lite` (default) | Any repository; governance that pays for itself | `AGENTS.md`, `CLAUDE.md`, `RUNBOOK.md`, `config.yaml`, the two Stage templates, the classification script; no Stage documents; no first change unless asked |
| `heavy` | Security/compliance, production infrastructure, or the user asks for a Stage layer | lite + `docs/architecture.md` draft + one Stage brief for the first slice (with an environment/data boundary table and evidence layers in the AC table) + a mini change map when changes overlap or run in parallel |

The profiles differ only in how much governance is generated. Both run on the solo developer profile: no owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope is asked for or generated. See `references/profiles.md`.

Default to `lite`. Stage documents are lazy: add a one-page brief later when a trigger fires, which costs nothing.

### 4. Plan and dry-run

Before writing, output:

- mode and profile;
- files to create, modify, or skip;
- placeholders that will be replaced;
- open decisions and their impact;
- validation commands;
- what will not change.

Wait for confirmation. Do not write files during the dry-run.

### 5. Generate in dependency order

Use templates from `assets/` and replace every `{{PLACEHOLDER}}`. Do not leave angle-bracket or double-brace placeholders in generated files unless they are intentional documentation examples.

1. `openspec/config.yaml` — schema, project context, artifact rules, apply/archive guidance.
2. `AGENTS.md` — project identity, truth-source table, lanes, hard constraints, safety rules, prohibitions, skills, and pointers to the RUNBOOK for workflow and commands. Replace `{{OPENSPEC_INSTALL}}` with the verified install method (for example `global npm` or `project-local pnpm`); keep the exact command prefix and the command list only in `RUNBOOK.md` §8.
3. `CLAUDE.md` — create it as a relative symlink to `AGENTS.md` (`ln -s AGENTS.md CLAUDE.md`, run from the project root) so Claude Code reads the single source of truth and other agents keep reading `AGENTS.md` directly. Do not write a full copy. If symlink creation fails (e.g. Windows without developer/admin mode, or a filesystem that does not support symlinks), fall back to `assets/CLAUDE.template.md`: copy it to `CLAUDE.md` (it is a thin `@AGENTS.md` import shim). Never duplicate rules in `CLAUDE.md`.
4. `docs/workflow/RUNBOOK.md` — lanes, lazy triggers, confirmations, change lifecycle, Stage-lite lifecycle, service start/stop grading (§7.1), commands, common errors.
5. `docs/workflow/templates/stage-brief.md` and `docs/workflow/templates/change-map.md` — project-local templates, copied from `assets/`. They are plans, not OpenSpec artifacts: never put them under `openspec/`.
6. `scripts/governance/` — copy `assets/governance/check_env_level.py` and `assets/governance/README.md`. Keep the relative layout `scripts/governance/` so the default `--root` (two levels above the script) resolves to the repository root. Do not edit the script; it is generic and standard-library only.
7. `docs/architecture.md` — only when the interview produced components and constraints worth recording (`heavy`: required). Mark it clearly as a draft and list unknowns as open questions. Never present it as approved.
8. `README.md` — add a short "开发流程" section linking AGENTS/RUNBOOK/OpenSpec. Do not rewrite the whole README. Do not add a generated status block.
9. `docs/stages/stage-1-<slice>-brief.md` — only when a Stage-lite trigger fires for the first slice (`heavy`: required when the slice needs two or more changes or crosses a boundary). One page: purpose, deliverables and non-deliverables, change list, AC table, open decisions, exit conditions, confirmation record. No behavior requirements.
10. `docs/stages/stage-1-<slice>-change-map.md` — only when two in-flight changes write the same directory or capability, changes run in parallel, or one change must wait for another.
11. First OpenSpec change — only when the user names the first vertical slice and asks for it:

```bash
openspec new change <change-name>
openspec instructions proposal --change <change-name>
openspec instructions specs --change <change-name>
openspec instructions tasks --change <change-name>
```

Write `proposal.md`, delta specs, `tasks.md`, and `design.md` only if needed. Keep the first change to one vertical slice.

### 6. Validate

Run and record:

```bash
openspec doctor
openspec list
openspec list --specs
openspec validate --all --strict
git diff --check
python3 scripts/governance/check_env_level.py --self-test
grep -RIn --exclude-dir=.git --exclude-dir=node_modules '{{' AGENTS.md CLAUDE.md README.md docs openspec 2>/dev/null || true
```

Also check:

- no `{{` placeholders remain in generated files;
- no `openspec/templates/` directory, no local OpenSpec wrapper script;
- links resolve;
- every requirement has at least one scenario;
- no secrets, real customer data, fake evidence, or fake test results;
- generated docs do not claim implementation or approval;
- no generated document asks for an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope;
- no generated file introduces a stage status file, a generated status block, a traceability matrix, or a gate runner;
- when a Stage brief exists, every AC names the change that carries it, and evidence cells are empty or `planned`, never `verified`.

If validation fails, report the exact failure. Do not call the initialization complete.

### 7. Hand off

Return:

```text
Mode: new | adopt
Profile: lite | heavy
Toolchain: OpenSpec <version>; Node <version>; global | project-local
Created/modified: ...
Validation: ...
Open decisions: ...
Next action: ...
```

State clearly:

- what is draft vs confirmed;
- what is not implemented;
- that a Stage brief, when generated, needs the user's G0 confirmation before implementation;
- that implementing the first change needs separate authorization.

## Definition of done (closed loop)

Initialization is complete only when all of these are true:

- Node and npm were detected and recorded; the OpenSpec version is recorded;
- the directory is a git repository, or `git init` was explicitly approved and no commit was made;
- the install method (global/project-local) and command prefix are recorded in the generated docs;
- `openspec doctor`, `openspec list`, and `openspec list --specs` run without unexpected errors;
- `openspec validate --all --strict` passes;
- `check_env_level.py --self-test` passes;
- generated docs have no unresolved placeholders, broken local links, fake evidence, or claims of implementation/approval;
- Stage documents exist only when a trigger fired, and the brief fits one page;
- `git diff --check` passes, and the user has seen the file list and validation results;
- no generated file requires an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope;
- remaining install/approval actions are explicitly listed in the handoff.

If any item is missing, report the initialization as incomplete, not as done.

This definition closes the **governance/planning skeleton**, not product delivery. Implementing the first change, archiving it, and exiting a delivery are separate confirmations handled by `stage-change-workflow`.

## Artifact rules

- Stage brief (lazy): purpose, deliverables and non-deliverables, change list, AC table (`编号 | 验收条件 | 承载 change | 证据`), open decisions, three exit conditions, confirmation record. One page. No behavior requirements.
- Mini change map (lazy): change list with `depends_on`, owned directories and archive order; shared files with an owning change; parallel hints. No status, no waves, no per-change gates.
- Change proposal: five lines are enough — what changes, out of scope, key constraints, one verifiable acceptance sentence, capabilities; add why-now and impact only when they are not obvious. One page or less.
- Delta specs: `## ADDED/MODIFIED/REMOVED Requirements`; one observable behavior per requirement; SHALL/MUST; at least one `#### Scenario` with WHEN/THEN.
- `tasks.md`: independently verifiable checkbox tasks in dependency order; each states its verification; five or fewer tasks go under a single `##` group. No owner, deadline or SLA columns.
- `design.md`: only for cross-cutting, data, interface, dependency or migration decisions.
- No traceability matrix, no stage status file, no generated status block, no wave gates.
- Do not put Stage AC IDs into long-lived capability names or requirement headings.
- New capabilities need a `## Purpose` of at least 50 characters.
- Zero delta is allowed only for behavior-preserving work, with `skip_specs: true` and a reason.
- A deletion-only change is separate from a creation change (`*-cleanup`).
- An undecided upstream contract is an open decision in the brief with the change that will settle it; a downstream delivery never requires an upstream archive before it may start.

## Stop conditions

Stop and ask before continuing when:

- the repository has unrelated uncommitted changes;
- auth, data classification, or production boundary is unknown for a slice that needs it;
- the first slice is too large to demonstrate end to end;
- an existing open change conflicts with the proposed Stage;
- OpenSpec is missing, or the Node version is below 22.20.0;
- the directory is not a git repository and the user has not approved `git init`;
- the agent cannot run shell commands and cannot hand off the exact commands;
- an install/upgrade would be global, require `sudo`, change the registry, or write outside the repository;
- the user asks to skip validation, fabricate evidence, or auto-approve.

## Assets

- `assets/AGENTS.template.md`
- `assets/CLAUDE.template.md`
- `assets/RUNBOOK.template.md`
- `assets/openspec.config.yaml`
- `assets/architecture.template.md`
- `assets/stage-brief.template.md`
- `assets/change-map.template.md`
- `assets/governance/check_env_level.py`
- `assets/governance/README.md`
- `references/profiles.md`
- `references/toolchain.md`
