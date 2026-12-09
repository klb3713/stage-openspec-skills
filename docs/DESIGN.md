# Design

## Problem

Agent-assisted delivery tends to collapse into one of two patterns:

- **Every feature is a small change.** The main specs stay current, but no one
  owns the larger delivery, its acceptance criteria, or its evidence.
- **Every delivery is one large change.** The program is visible, but behavior
  contracts stay stale until the end, review is all-or-nothing, and archive is
  mistaken for completion.

The missing distinction is between **program governance** and **behavior
change**. OpenSpec is good at the second. The Stage layer supplies the first
without duplicating OpenSpec's behavior requirements.

## Two levels

```text
Stage (program)
├── change A (behavior delta)
├── change B (behavior delta)
└── change C (behavior delta)
```

- A **Stage** is a delivery container. It defines scope, non-goals, acceptance
  criteria, resource/security preconditions, evidence expectations, and exit.
- An **OpenSpec change** is a behavior delta. It defines why the change is
  needed, the requirements/scenarios, design decisions when necessary, tasks,
  and traceability to Stage ACs.
- A **capability spec** is the current behavior contract. It is created and
  updated by archived changes, not by the Stage brief.

A Stage may contain one or several changes. A change may exist without a new
Stage when it does not change the program. A change is archived when its
behavior and evidence are complete; a Stage exits only after all required
changes are archived, the Stage ACs have evidence, the delivery report exists,
the documents are synchronized with the status source, and the developer
confirms exit.

## Change map and waves

A Stage with several changes needs one more document: the change map
(`docs/stages/stage-N-*-change-map.md`). It answers what the brief does not:
which change may start after which, what can run at the same time, which change
owns each shared directory or capability, and what must be true before the next
batch starts.

- **The table is the truth.** Dependencies, wave membership and directory
  ownership live in one table; the mermaid graph and the wave sections are
  derived views. "Owner" in this table means **the change that owns a path or
  capability**, never a person.
- **A wave is a decision, not a topological layer.** Batching follows dependency
  shape, environment availability and merge conflicts, and the map records the
  reason. Two unrelated changes may still be split across waves; a change never
  shares a wave with a producer it depends on.
- **Wave gates are mechanical records, not sign-offs.** Each wave ends with the
  governance command for that gate, and the script records a `pass`/`fail` row.
  No row means not passed. No person confirms a wave.
- **OpenSpec does not model this.** It has artifact dependencies inside one
  change and allows several active changes at once, but no cross-change
  dependency, no wave, and no gate. The map is the repository's own planning
  layer; it never enters `openspec/` and never restates behavior.
- **Archive order follows the map.** Two changes that write the same capability
  archive one at a time, in the order the map declares.

## Source of truth

| Question | Source |
|---|---|
| Why does this project exist and how is it structured? | `docs/architecture.md` |
| What is the current program scope and exit condition? | current Stage brief |
| What order can changes run in, and which change owns which directory? | current Stage change map |
| What behavior is true now? | archived OpenSpec capability specs |
| What behavior is changing? | active OpenSpec change |
| What is the status of the program? | `docs/stages/<stage>/status.json` |
| What evidence was actually produced? | delivery report and change traceability |
| How should an agent behave? | `AGENTS.md`, `CLAUDE.md`, `RUNBOOK.md` |

A Stage brief must not restate behavior requirements. If it does, the project
has two competing specs. The brief names the changes and the ACs; the delta
spec owns the behavior text.

## Gates

| Gate | Kind | Passes when | Does not mean |
|---|---|---|---|
| G0 — Stage start | human confirmation | The developer confirms the Stage brief: scope, non-goals, ACs, and the red lines that apply | That any change is designed or implemented |
| Wave gate | mechanical record | `run_all.py --stage <stage> --gate <gate-id>` records `pass`; no row means not passed | A sign-off; no person confirms a wave |
| Change archive | mechanical record | Tasks complete or explicitly deferred; traceability has evidence; `openspec validate --all --strict` passes; documents agree with `status.json` | Stage exit, production readiness, or that all ACs are proven |
| E — Stage exit | human confirmation | Required changes archived; every Stage AC evidenced or explicitly not passed; report written; `verify_stage_status.py --stage <stage> --check-docs` passes; the developer confirms | That future changes are approved |

Human confirmation happens **only twice per Stage**: G0 at the start and E at
exit. Every other gate is a mechanical record written by the governance script.

The skills stop and ask at those two points; they are instructions for an agent,
not a runtime permission system. They never auto-approve a design, auto-archive
a change, auto-commit, or declare a Stage exited, and they never delete an
assertion or broaden a skip to make a gate pass. Archive and commit stay explicit
actions: the agent shows the command and waits for the user to authorize it.

## Solo developer profile

The default profile is the solo developer profile: one developer, and no named
owner, reviewer, approver, or signer anywhere in the generated documents. What
used to be a human sign-off is now either a mechanical check or one of the two
Stage confirmations.

**Mechanical classification.** `python3 scripts/governance/check_env_level.py`
decides the operation level from the command, the environment, the target and
the data. Development or test environment plus synthetic data and no red line is
**L1** and runs without asking.

**Red lines are always L2 and always stop for confirmation:** production or
pre-production, real data or real credentials, public exposure, disabling
authentication, `GRANT`/`REVOKE`, new infrastructure, and irreversible
operations. No profile, gate, or argument downgrades a red line.

**Single status source.** `docs/stages/<stage>/status.json` (schema
`stage-status.v1`) is the only place Stage state lives.
`python3 scripts/governance/generate_status_docs.py --stage <stage> --sync`
regenerates the status file and injects a status block into the files listed in
`generated_targets`, between `<!-- BEGIN STATUS.GENERATED (<stage>) -->` and
`<!-- END STATUS.GENERATED (<stage>) -->`.
`python3 scripts/governance/verify_stage_status.py --stage <stage> --check-docs`
fails when a document and the status source disagree, so a hand-edited status
block cannot survive.

**Evidence baseline.** `evidence_baseline.commit_sha` plus a clean working tree.
`ci_run_id` is not required.

**One command.** `python3 scripts/governance/run_all.py --stage <stage>
[--gate <gate-id>]` runs the tool self-checks, verifies the repository,
regenerates the documents, and re-checks consistency. Tool self-checks are hard
failures; repository findings are reported and only escalated with `--strict` or
`CI=true`.

**Change shape.** A deletion-only change and a creation change must not share one
change (`*-cleanup`). An upstream contract with status `UNSPECIFIED` must name a
`successor_change`, and a downstream Stage must not require an upstream change to
be archived before it can start.

## Skill roles

| Skill | Responsibility | Boundary |
|---|---|---|
| `stage-openspec-init` | Detect the toolchain; create a minimal governance skeleton and one first change; validate it | No product code; no Stage approval; no archive |
| `stage-project-bootstrap` | Audit an existing governance layer; make the smallest repair to stale links, commands, or status | No new governance layer; no history rewrite; no bulk Stages |
| `stage-change-workflow` | Classify work; create/continue/archive a change; prepare a Stage exit | No automatic approval, archive, or exit; no fake evidence |

The handoffs are deliberate:

```text
new/ungoverned repo        -> stage-openspec-init
governed but drifted repo  -> stage-project-bootstrap
daily work                 -> stage-change-workflow
```

## Profiles

The profiles decide **how much governance is generated**. They do not decide
team size, and they do not add approvers or reviewers.

| Profile | Use when | Governance generated |
|---|---|---|
| `light` | Prototype or internal tool; no production data, no external users | Rules + OpenSpec; no Stage layer |
| `standard` | Normal product with several changes over time | Stage 0 baseline + current Stage brief + status source + one change |
| `heavy` | Security/compliance boundary, production infrastructure, audit trail | Standard + stricter evidence layers and an explicit environment/data table |

The default is the solo developer profile at `standard` governance. A new project
should not copy a large historical Stage backlog. Start with one Stage and one
vertical slice; add Stages when the program actually needs them.

## Design decisions

- **Repo-local, not a global framework.** The generated files are reviewable and
  versioned with the project. There is no hidden runtime.
- **Official OpenSpec CLI.** `openspec new change`, `openspec instructions`,
  `openspec validate`, and `openspec archive` are the only supported path. No
  `openspec/templates/` copy flow and no local wrapper.
- **Exact toolchain.** OpenSpec 2.1.0 and Node.js >= 22.20.0 are pinned because
  skill instructions depend on specific CLI behavior. Missing or mismatched
  toolchains stop the flow.
- **Approval-gated installation.** A skill may guide installation, but it must
  show the command and scope and wait. No silent global install, `sudo`, or
  `latest`.
- **No named roles.** The generated documents require no owner, reviewer,
  approver, signer, deadline, SLA, WIP limit, CI run id, or authorization
  envelope. In a change map, "owner" means the change that owns a path or
  capability.
- **Mechanical over ceremonial.** Classification, status, and consistency are
  decided by scripts under `scripts/governance/`, not by a person remembering a
  rule. Human confirmation is reserved for G0 and E, and for red lines.
- **Traceability without permanent AC IDs in capabilities.** Stage AC IDs live
  in the brief, traceability file, and report. Capability names describe
  behavior, not program history.
- **No fake completion.** A scaffold, a passing unit test, or an existing
  directory is not production evidence. Unknowns become open decisions.

## Non-goals

- A project management system, scheduler, or approval database.
- A replacement for OpenSpec, Jira, GitHub Issues, or a CI system.
- A code generator for product features.
- A guarantee that an agent followed the process. The skills reduce ambiguity;
  they do not enforce policy at runtime.
- A universal install format for every agent. Claude Code auto-discovers
  `.claude/skills`; other agents read `SKILL.md` directly.

## Failure modes

| Failure | Symptom | Mitigation |
|---|---|---|
| Two sources of truth | Stage brief and capability spec both define behavior | Brief references change/capability paths; delta spec owns behavior |
| Mega-change | One change covers a whole program and never archives | Stage container + several focused changes |
| Change inflation | Dozens of tiny changes with no program container | Stage brief + AC traceability + a change map that records dependencies |
| Archive mistaken for exit | Change archived, Stage marked done without evidence | Separate gates and explicit exit checklist |
| Hand-edited status | A document's status block disagrees with `status.json` | `verify_stage_status.py --check-docs` fails; regenerate with `--sync` |
| Gate passed by weakening it | An assertion is deleted or a skip broadened until the gate passes | Never delete assertions or broaden skips; fix the cause |
| Red line treated as L1 | A production or real-data operation runs without confirmation | `check_env_level.py` classifies it L2; red lines are never downgraded |
| Skill becomes the rule source | Generated `AGENTS.md` is stale; agents follow the skill | Skill reads repository rules; generated files are authoritative |
| Toolchain drift | Old/new OpenSpec CLI behaves differently | Exact version check; stop and ask |
| Silent install | Agent changes the machine or global prefix | Show command/scope; require approval; re-check |
| Fake evidence | Scaffold or synthetic fixture presented as production proof | Evidence layers; unknown = not passed |

## Compatibility

The instructions target OpenSpec 2.1.0 and Node.js 22.20.0 or newer. When
upgrading either, update:

- `skills/stage-openspec-init/references/toolchain.md`;
- the generated `AGENTS.md`/`RUNBOOK.md` guidance in `assets/`;
- README, README.zh-CN, and the validation workflow;
- the `CHANGELOG.md` entry.

Because the skills are instructions rather than code, they cannot detect every
future CLI change. Treat the pinned version as part of the contract.
