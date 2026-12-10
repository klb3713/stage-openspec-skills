# Stage + OpenSpec Skills

Three repo-local skills that help coding agents run repository work through the **lightest lane that fits**:

- **Fast Track** — no observable behavior change: a normal commit plus verification;
- **light-change** — the default for a behavior change: one OpenSpec change with `proposal.md`, a delta spec (or `skip_specs: true`), `tasks.md`, and `design.md` only when needed;
- **Stage-lite** — a one-page brief, created only when a delivery needs two or more changes, crosses a boundary, or spans sessions.

A single change never gets a Stage. The skills are instructions, not a framework. They do not add a runtime dependency, a server, or a second source of truth. The generated repository files are the rules; the skills only help an agent follow them.

## Why this exists

A single "write a spec" workflow usually breaks in one of two ways:

1. every feature becomes a tiny isolated change, so nobody owns the larger delivery or its evidence;
2. every delivery becomes one giant change, so the main specs stay stale until the very end.

This project separates the two concerns and keeps the second one cheap:

| Layer | Question it answers | Artifact |
|---|---|---|
| Stage-lite (lazy) | What are we delivering, what has to be true to exit, and what evidence exists? | one-page `docs/stages/stage-N-*-brief.md` |
| OpenSpec change | What behavior changes, and how do we verify it? | `openspec/changes/<change>/` |
| Capability spec | What is true now? | `openspec/specs/<capability>/spec.md` |

A Stage-lite delivery can contain several changes; a change stands alone when no trigger fires. **Change archive is not delivery exit.**

A Stage-lite delivery whose changes overlap or run in parallel also keeps a mini change map (`docs/stages/stage-N-*-change-map.md`): `depends_on`, which change owns each directory or capability, archive order, shared files with an owning change, and parallel hints. In a change map, "owner" always means **the change that owns a path or capability**, never a person. OpenSpec has no cross-change dependency model, so the map stays a repository planning document — it is not an OpenSpec artifact and does not restate behavior.

## Lanes

| Lane | Use when | Artifacts | Stops |
|---|---|---|---|
| Fast Track | No observable behavior change: style, docs, config, behavior-preserving bug fix | normal commit + verification | none |
| light-change (default for behavior change) | One capability, one behavior boundary, no overlapping in-flight change, no new security/data boundary | `proposal.md` + delta spec (or `skip_specs: true`) + `tasks.md`; `design.md` only when needed | archive confirmation |
| Stage-lite | The delivery needs two or more changes for one outcome, crosses a domain or capability boundary, adds a security/data/public-API boundary, or spans sessions | one-page Stage brief + light-change artifacts per change; a mini change map only on overlap or parallelism | G0 (brief) and E (exit) |

Starting light and adding a brief later costs nothing; the reverse costs rework.

**Lazy triggers.** Create a brief only when at least one of these holds: the outcome needs two or more changes; the work crosses a domain or capability boundary, or introduces a new security, data, or public-API boundary; the work spans sessions or weeks; the user asks for a Stage. Create a mini change map only when two in-flight changes write the same directory or the same capability, when changes run in parallel, or when one change must wait for another. Without a map, the standing rule is enough: changes that write the same capability archive one at a time, with `openspec validate <change-name> --strict` between them.

**Change directory names.** Capability/behavior changes use `<domain>-<object>`; support changes that create no capability use `<domain>-<purpose>`; deletion-only changes use `<domain>-<object>-cleanup` and stay separate from the creation change. An existing change directory is never renamed to fit the convention.

## Governance model: the solo developer profile

The default posture is the **solo developer profile**: one developer works alone, and the generated documents name no owner, reviewer, approver, or signer.

**Enforced mechanically**

- **Mechanical classification.** `python3 scripts/governance/check_env_level.py` decides the operation level from the command, the environment, the target and the data. Development or test environment + synthetic data + no red line is **L1** and runs without asking.

**Stops for confirmation — triggered by risk, not by lane**

| Trigger | What happens |
|---|---|
| Red line: production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible | Stop every time. Classify with `check_env_level.py` first; the script never authorizes anything. |
| Confirmed scope, acceptance condition, or lane changes | Stop and re-confirm. |
| Stage-lite start (G0) | Present the one-page brief and wait. |
| Stage-lite exit (E) | Present the acceptance table with evidence and wait. |
| Archive | Ask once before `openspec archive`, unless the request already said to implement and archive. |

A request that already asks for the implementation ("实现 X", "fix Y") is the plan confirmation. A request to plan, investigate, or review is not: artifacts existing is not authorization to implement.

**Never**

- Never auto-approve a design, auto-archive a change, auto-commit, or declare a delivery exited.
- Never delete assertions or broaden skips to make a check pass.
- Never recreate `openspec/templates/` or a local OpenSpec wrapper script.

**Change shape rules**

- A deletion-only change and a creation change must not share one change (`*-cleanup`).
- An undecided upstream contract is an open decision in the brief that names the change which will settle it; a downstream delivery never requires an upstream archive before it may start.

**No status layer.** A repository keeps no Stage status file, no generated status block, no traceability matrix, and no gate runner. A change's completeness is OpenSpec task checkboxes plus `openspec status --change <name>`; delivery evidence lives in the brief's acceptance table, which names the carrying change and the evidence for each acceptance condition. The only governance script is `skills/stage-openspec-init/assets/governance/check_env_level.py` with its `README.md`, copied into a target repository as `scripts/governance/`.

**Migrating an older layer.** A repository that still carries `docs/stages/<stage>/status.json`, `<!-- BEGIN STATUS.GENERATED … -->` blocks, traceability matrices, wave gates, per-change `evidence/` folders, or the old status/gate scripts migrates with [`stage-project-bootstrap`](skills/stage-project-bootstrap/SKILL.md), section "Migrating an older governance layer". Nothing is deleted without a diff and an explicit confirmation.

## Included skills

| Skill | Use it for | It will not |
|---|---|---|
| [`stage-openspec-init`](skills/stage-openspec-init/SKILL.md) | Create a minimal Stage + OpenSpec governance skeleton in a new or ungoverned repository; detect and guide OpenSpec installation | Write product code, approve a Stage, archive a change, or commit automatically |
| [`stage-project-bootstrap`](skills/stage-project-bootstrap/SKILL.md) | Audit and minimally repair an existing governance layer whose docs or commands have drifted; migrate an older status-file and wave-gate layer to the lazy model | Create a new governance layer, bulk-create Stages, or implement features |
| [`stage-change-workflow`](skills/stage-change-workflow/SKILL.md) | Pick the lightest lane; create only that lane's artifacts; stop at the risk-triggered confirmations | Auto-approve, auto-archive, auto-exit a delivery, or fake evidence |

`stage-openspec-init` is the entry point. The other two are the daily operator and the repair/migration path.

## Requirements

- **Node.js >= 22.20.0** (the OpenSpec CLI engine requirement).
- **OpenSpec 2.1.0** for installs; [`references/toolchain.md`](skills/stage-openspec-init/references/toolchain.md) pins it. The skills call `openspec new change`, `openspec instructions`, `openspec validate <change-name> --strict` at archive, `openspec validate --all --strict` at Stage-lite exit, `openspec status --change`, and `openspec archive`.
- **git**. The skills read `git status` and never commit without approval.
- **Python 3** (standard library only) for the generated `scripts/governance/check_env_level.py`.
- An agent that can read files and run shell commands (Claude Code, Codex, or another coding agent).

Version policy: a missing `openspec` stops the flow and points to `references/toolchain.md`; a version other than 2.1.0 is reported and work continues as long as the commands behave as documented; stop only when a command's output contradicts the workflow. Nothing is installed or upgraded from the skills.

The init skill detects the toolchain first. If OpenSpec is missing, it gives an exact install command and waits for approval; it does not silently install, upgrade, or use `sudo`/`latest`.

## Language

The skills are written in English. That is the canonical instruction language; there is no separate full translation that could drift.

- **Replies follow the user.** A Chinese request gets a Chinese reply.
- **Generated documents follow the project.** `stage-openspec-init` writes `AGENTS.md`, `RUNBOOK.md`, Stage briefs, and change prose in the project's primary language (set in `openspec/config.yaml`). Chinese projects normally use Chinese for these files.
- **OpenSpec structure stays English.** Headings such as `## ADDED Requirements`, `SHALL`/`MUST`, CLI commands, file paths, and identifiers are not translated.
- **Chinese triggers are included.** Each skill's `description` ends with Chinese trigger phrases such as `建立 Stage/OpenSpec 治理` or `准备归档`, so Chinese requests route correctly without a full translated copy.

See the [Chinese glossary](docs/GLOSSARY.zh-CN.md) for the terminology used in this repository.

## Install

The skills are **repo-local**. There is no global package to install.

### Claude Code

```bash
git clone https://github.com/klb3713/stage-openspec-skills.git
cd /path/to/your-project
mkdir -p .claude/skills
cp -R /path/to/stage-openspec-skills/skills/* .claude/skills/
```

Claude Code auto-discovers `.claude/skills/<name>/SKILL.md`. If you prefer a live checkout, symlink each skill instead of copying.

### Codex and other agents

There is no universal skill installer. Clone this repository and either:

- point the agent at `skills/<name>/SKILL.md` and the files it references; or
- copy the skill directory into the agent's project-local skills directory; or
- add a short line to the project's `AGENTS.md`:

```text
For Stage/OpenSpec work, read skills/stage-openspec-init/SKILL.md (and its references/assets) before acting.
```

Do not copy only `SKILL.md`: `stage-openspec-init` also needs `assets/` and `references/`.

### Verify

From this repository:

```bash
node scripts/check-skills.mjs
```

In a target project, after the toolchain is available:

```bash
openspec --version   # 2.1.0 is the pinned target for installs; report any other version
openspec doctor
```

## Quick start

### New repository

```text
Use stage-openspec-init for this repository.
Mode: new. Profile: lite.
First do a read-only audit, then show me:
- the files you will create,
- placeholders and open decisions,
- the toolchain plan,
- validation commands.
Do not write files until I confirm.
```

Review the dry-run. After confirmation, the skill creates a minimal governance skeleton. It creates Stage documents only when a trigger fires, and a first OpenSpec change only when you name the first vertical slice and ask for it. It stops before implementation. The solo developer profile is the default; `Profile:` only selects how much governance is generated.

Then implement the first change through the workflow:

```text
Use stage-change-workflow to classify and plan the next slice.
Read AGENTS.md, the RUNBOOK, and the OpenSpec specs first.
Do not write code until I approve the plan.
```

Daily work has no status command: progress is OpenSpec task checkboxes and `openspec status --change <name>`, and delivery evidence is the brief's acceptance table.

### Existing repository

```text
Use stage-project-bootstrap to audit this repository's Stage/OpenSpec governance.
Report drift as a table: area | finding | severity | proposed action.
Do not create missing governance files; hand off to stage-openspec-init if the layer is absent.
Do not rewrite history or bulk-create Stages.
```

If the audit finds status files, generated status blocks, traceability matrices, wave gates, or the old status/gate scripts, the same skill migrates them to the lazy Stage-lite model and shows the diff before each deletion.

## What `stage-openspec-init` generates

For the `lite` profile (the default):

```text
AGENTS.md
CLAUDE.md                              # relative symlink to AGENTS.md
README.md                              # only a short workflow section
docs/workflow/RUNBOOK.md
docs/workflow/templates/stage-brief.md
docs/workflow/templates/change-map.md
scripts/governance/
  check_env_level.py
  README.md
openspec/config.yaml
```

Everything else is lazy:

- `docs/stages/stage-1-<slice>-brief.md` — only when a Stage-lite trigger fires for the first slice;
- `docs/stages/stage-1-<slice>-change-map.md` — only when two in-flight changes write the same directory or capability, changes run in parallel, or one must wait for another;
- `docs/architecture.md` — a clearly marked draft, only when the interview produced components and constraints worth recording;
- `openspec/changes/<first-change>/` (`proposal.md`, `specs/<capability>/spec.md`, `tasks.md`, `design.md` only when needed) — only when the user names the first vertical slice and asks for it.

The `heavy` profile adds a required `docs/architecture.md` draft, one Stage brief for the first slice (with an environment/data boundary table and evidence layers in the AC table), and a mini change map when changes overlap or run in parallel. Neither profile generates a stage status file, a generated status block, a traceability matrix, or a gate runner. See [`references/profiles.md`](skills/stage-openspec-init/references/profiles.md).

Templates are Chinese-first examples. The skill writes generated documents in the project's primary language; translate the template content or let the agent do it. OpenSpec structural headings and `SHALL`/`MUST` stay in English.

## Safety invariants

- No silent global install, upgrade, `sudo`, or `latest`.
- No automatic approval, archive, commit, delivery exit, or production claim.
- No fake authentication, real-data evidence, thresholds, test results, or upstream success.
- No `openspec/templates/` copy flow and no local wrapper script; use the official CLI.
- No reading `.env` values, tokens, customer data, or unredacted samples.
- No red line is ever downgraded to L1: production/pre-production, real data or real credentials, public exposure, disabling authentication, `GRANT`/`REVOKE`, new infrastructure, and irreversible operations always stop for confirmation.
- No assertion is deleted and no skip is broadened to make a check pass.
- Unknowns become explicit open decisions, not invented facts.

## Repository layout

```text
skills/
  stage-openspec-init/
    SKILL.md
    assets/            # template files copied into the target repo
      governance/      # check_env_level.py + README.md, copied to scripts/governance/
    references/        # toolchain and profile details
  stage-project-bootstrap/
    SKILL.md
  stage-change-workflow/
    SKILL.md
docs/
  DESIGN.md
  GLOSSARY.zh-CN.md
  WALKTHROUGH.md
  installation.md
scripts/
  check-skills.mjs
.github/workflows/check.yml
```

## Development

```bash
node scripts/check-skills.mjs
```

The check validates frontmatter, skill names, required assets, local links, and accidental absolute paths. It has no dependencies.

## Compatibility

- OpenSpec CLI: **2.1.0** (pinned for installs; another version is reported and work continues while the commands behave as documented)
- Node.js: **>= 22.20.0**
- Agent: Claude Code, Codex, or any agent that can read `SKILL.md` and run shell commands
- Versioning: `0.x` until the skill contract stabilizes; pin the repository revision you use in a project

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Changes to the workflow model should be discussed in an issue before editing the skills.

## License

MIT. See [`LICENSE`](LICENSE).
