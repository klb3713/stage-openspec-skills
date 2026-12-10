# Design

## Problem

Agent-assisted delivery tends to collapse into one of two patterns:

- **Every feature is a small change.** The main specs stay current, but no one
  owns the larger delivery, its acceptance criteria, or its evidence.
- **Every delivery is one large change.** The program is visible, but behavior
  contracts stay stale until the end, review is all-or-nothing, and archive is
  mistaken for completion.

The missing distinction is between **delivery scope** and **behavior change**.
OpenSpec is good at the second. The Stage layer supplies the first without
duplicating OpenSpec's behavior requirements — but only when a delivery is
actually larger than one change.

The second failure mode has a third variant that the original design ignored:
governance that is heavier than the work it governs. A status file, a generated
status block, a traceability matrix and a gate runner cost time on every change,
including the many changes that never needed a program container at all. The
current model pays that cost only when a trigger fires.

## Three lanes

```text
Fast Track        (no behavior change)
light-change      (one behavior delta)          <- default for behavior change
Stage-lite        (brief)
├── change A (behavior delta)
└── change B (behavior delta)
```

- A **Stage-lite brief** is a one-page delivery container: purpose, deliverables
  and non-deliverables, change list, acceptance table, open decisions, exit
  conditions, confirmation record. It never restates behavior requirements.
- An **OpenSpec change** is a behavior delta: what changes, what is out of
  scope, key constraints, one verifiable acceptance sentence, the requirements
  and scenarios, design decisions when necessary, and tasks.
- A **capability spec** is the current behavior contract. It is created and
  updated by archived changes, not by the brief.

A single change never needs a Stage. When no trigger fires, the agent creates no
brief, no change map, no status file and no traceability matrix. Starting light
and adding a brief later costs nothing; the reverse costs rework.

**Lazy triggers.** A brief is created only when the outcome needs two or more
changes, when the work crosses a domain or capability boundary or introduces a
new security, data or public-API boundary, when the work spans sessions or weeks,
or when the user asks for a Stage. A mini change map is created only when two
in-flight changes write the same directory or capability, when changes run in
parallel, or when one change must wait for another. A new endpoint inside an
existing capability that keeps the current auth, data semantics and external
contract is not a new boundary; a new externally consumed contract, a new auth
or authorization path, new data semantics or a schema migration is.

A change is archived when its behavior and evidence are complete. A Stage-lite
delivery exits only after every required change is archived, every acceptance
condition has evidence or is marked `not passed`, and the developer confirms.

## Mini change map

A delivery whose changes overlap or run in parallel needs one more document: the
mini change map (`docs/stages/stage-N-*-change-map.md`). It answers what the
brief does not: which change may start after which, what can run at the same
time, which change owns each shared directory or capability, and in which order
changes archive.

- **The table is the truth.** `depends_on`, owned directories and archive order
  live in one table. "Owner" in this table means **the change that owns a path or
  capability**, never a person.
- **No waves and no per-change gates.** The map records dependencies and
  ownership, not batches to be signed off. Without a map, the standing rule is
  enough: changes that write the same capability archive one at a time, with
  `openspec validate <change-name> --strict` between them.
- **Shared files have an owning change.** Other changes hand over their fragment;
  the owning change merges it.
- **OpenSpec does not model this.** It has artifact dependencies inside one
  change and allows several active changes at once, but no cross-change
  dependency and no ownership. The map is the repository's own planning layer; it
  never enters `openspec/` and never restates behavior.

## Source of truth

| Question | Source |
|---|---|
| Why does this project exist and how is it structured? | `docs/architecture.md` (a draft, when it exists) |
| What is the current delivery scope and exit condition? | current Stage brief, when a trigger fired |
| Which change may start after which, and which change owns which directory? | current mini change map, when changes overlap or run in parallel |
| What behavior is true now? | archived OpenSpec capability specs |
| What behavior is changing? | active OpenSpec change |
| What is the status of a change? | OpenSpec task checkboxes and `openspec status --change <name>` |
| What is the status of a delivery? | the brief's change list, acceptance table and confirmation record |
| What evidence was actually produced? | real command output, recorded in the brief's acceptance table |
| How should an agent behave? | `AGENTS.md`, `CLAUDE.md`, `RUNBOOK.md` |

A Stage brief must not restate behavior requirements. If it does, the project
has two competing specs. The brief names the changes and the acceptance
conditions; the delta spec owns the behavior text. The link from acceptance
condition to change to evidence lives in the brief's acceptance table — there is
no separate traceability matrix.

## Confirmations

Confirmation is triggered by risk, not by lane. Everything else runs without
stopping.

| Trigger | Kind | What happens | Does not mean |
|---|---|---|---|
| Red line: production/pre-production, real data or credentials, public exposure, disabled auth, `GRANT`/`REVOKE`, new infrastructure, irreversible | human confirmation, every time | Stop; classify with `check_env_level.py` first, then explain purpose, environment, data and impact | That the script authorized anything |
| Confirmed scope, acceptance condition, or lane changes | human confirmation | Stop and re-confirm | That the earlier confirmation still covers the new scope |
| Stage-lite start (G0) | human confirmation | Present the one-page brief and wait | That any change is designed or implemented |
| Stage-lite exit (E) | human confirmation | Present the acceptance table with evidence and wait | That future changes are approved |
| Archive | human confirmation, once | Ask before `openspec archive`, unless the request already said to implement and archive | Delivery exit, production readiness, or that all acceptance conditions are proven |

The user's request is the plan confirmation when it already asks for the
implementation. When the request was only to plan, investigate or review, the
agent presents the plan and waits: artifacts existing is not authorization to
implement.

The skills are instructions for an agent, not a runtime permission system. They
never auto-approve a design, auto-archive a change, auto-commit, or declare a
delivery exited, and they never delete an assertion or broaden a skip to make a
check pass. Archive and commit stay explicit actions: the agent shows the command
and waits for the user to authorize it.

## Solo developer profile

The default posture is the solo developer profile: one developer, and no named
owner, reviewer, approver, or signer anywhere in the generated documents.

**Mechanical classification.** `python3 scripts/governance/check_env_level.py`
decides the operation level from the command, the environment, the target and
the data. Development or test environment plus synthetic data and no red line is
**L1** and runs without asking.

**Red lines are always L2 and always stop for confirmation:** production or
pre-production, real data or real credentials, public exposure, disabling
authentication, `GRANT`/`REVOKE`, new infrastructure, and irreversible
operations. No profile, lane, or argument downgrades a red line.

**No status layer.** There is no Stage status file, no generated status block, no
traceability matrix and no gate runner. A change's completeness is OpenSpec task
checkboxes plus `openspec status --change <name>`; a delivery's state is the
brief's change list, acceptance table and confirmation record. `scripts/governance/`
holds exactly one script: the environment classifier.

**Change shape.** A deletion-only change and a creation change must not share one
change (`*-cleanup`). An undecided upstream contract is an open decision in the
brief that names the change which will settle it, and a downstream delivery never
requires an upstream change to be archived before it can start.

**Change naming.** Capability/behavior changes use `<domain>-<object>`; support
changes that create no capability use `<domain>-<purpose>`; deletion-only changes
use `<domain>-<object>-cleanup`. Names describe the behavior boundary, never
class names, file paths or acceptance IDs, and an existing directory is never
renamed to fit the convention.

## Skill roles

| Skill | Responsibility | Boundary |
|---|---|---|
| `stage-openspec-init` | Detect the toolchain; create a minimal governance skeleton, Stage documents only when a trigger fires, and a first change only when asked; validate it | No product code; no Stage approval; no archive |
| `stage-project-bootstrap` | Audit an existing governance layer; make the smallest repair to stale links, commands or documents; migrate an older status-file and wave-gate layer | No new governance layer; no history rewrite; no bulk Stages |
| `stage-change-workflow` | Pick the lightest lane; create only that lane's artifacts; run the risk-triggered confirmations; prepare an archive or a delivery exit | No automatic approval, archive, or exit; no fake evidence |

`stage-change-workflow` reports in a fixed shape — `Lane`, `Why`, `Artifacts`,
`Validation`, `Verified`, `Not verified`, `Open decisions`, `Next action` — so an
unverified item is always visible next to the verified ones.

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
| `lite` (default) | Any repository; governance that pays for itself | `AGENTS.md`, `CLAUDE.md`, `RUNBOOK.md`, `openspec/config.yaml`, the two Stage templates, the classification script; no Stage documents; no first change unless asked |
| `heavy` | Security/compliance, production infrastructure, or the user asks for a Stage layer | lite + `docs/architecture.md` draft + one Stage brief for the first slice (with an environment/data boundary table and evidence layers in the AC table) + a mini change map when changes overlap or run in parallel |

Both profiles run on the solo developer posture. Neither generates a stage status
file, a generated status block, a traceability matrix, or a gate runner. A new
project should not copy a large historical Stage backlog: start with one vertical
slice and add a brief when a trigger actually fires.

## Design decisions

- **Repo-local, not a global framework.** The generated files are reviewable and
  versioned with the project. There is no hidden runtime.
- **Official OpenSpec CLI.** `openspec new change`, `openspec instructions`,
  `openspec validate`, and `openspec archive` are the only supported path. No
  `openspec/templates/` copy flow and no local wrapper.
- **Pinned toolchain, tolerant runtime.** OpenSpec 2.1.0 and Node.js >= 22.20.0
  are pinned for installs because skill instructions depend on specific CLI
  behavior. A missing `openspec` stops the flow; another version is reported and
  work continues as long as the commands behave as documented; stop only when a
  command's output contradicts the workflow.
- **Approval-gated installation.** A skill may guide installation, but it must
  show the command and scope and wait. No silent global install, `sudo`, or
  `latest`, and no install or upgrade from the daily-work skills.
- **No named roles.** The generated documents require no owner, reviewer,
  approver, signer, deadline, SLA, WIP limit, CI run id, or authorization
  envelope. In a change map, "owner" means the change that owns a path or
  capability.
- **Lazy over ceremonial.** Documents exist when a trigger fires, not by default.
  Classification is mechanical because it must not depend on memory; everything
  else is a document an agent reads. There is no status generator, no gate runner
  and no traceability matrix to keep in sync.
- **Acceptance without permanent AC IDs in capabilities.** Acceptance IDs live in
  the brief, and the brief's acceptance table carries the link to the change and
  the evidence. Capability names describe behavior, not delivery history.
- **No fake completion.** A scaffold, a passing unit test, or an existing
  directory is not production evidence. Unknowns become open decisions.

## Non-goals

- A project management system, scheduler, or approval database.
- A Stage status source, a generated status block, a traceability matrix, or a
  gate runner.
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
| Mega-change | One change covers a whole delivery and never archives | Split by behavior boundary; a brief names the changes when a trigger fires |
| Change inflation | Dozens of tiny changes with no delivery container | A brief when the outcome needs two or more changes; its acceptance table names the carrying change |
| Stage for a single change | Process cost exceeds the benefit of the container | A single change never gets a Stage; add a brief only when a trigger fires |
| Archive mistaken for exit | Change archived, delivery marked done without evidence | Archive and exit are separate confirmations; exit needs the acceptance table with evidence |
| State drift | A document claims a status OpenSpec does not have | There is no status file to drift from; state is OpenSpec task checkboxes and the brief's confirmation record |
| Check passed by weakening it | An assertion is deleted or a skip broadened until the check passes | Never delete assertions or broaden skips; fix the cause |
| Red line treated as L1 | A production or real-data operation runs without confirmation | `check_env_level.py` classifies it L2; red lines are never downgraded |
| Skill becomes the rule source | Generated `AGENTS.md` is stale; agents follow the skill | Skill reads repository rules; generated files are authoritative |
| Toolchain drift | Old/new OpenSpec CLI behaves differently | Record the actual version; continue while commands behave as documented; stop when output contradicts the workflow |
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
