# Profiles

`stage-openspec-init` uses three profiles. They differ only in **how much governance is generated**, not in who has to approve anything: the solo profile is the default, and no profile asks for an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id or authorization envelope.

Pick the smallest profile that matches the real risk; do not default to heavy.

Every profile keeps the same hard rules: red lines always need explicit confirmation, classification is mechanical, Stage state has one source, and nothing is auto-approved, auto-archived, auto-committed or self-declared as exited.

## Light

Use when:

- prototype, internal tool, hackathon;
- no production data, no external users, no regulated boundary;
- the main need is a repeatable change workflow.

Generate:

```text
AGENTS.md
CLAUDE.md
docs/workflow/RUNBOOK.md
openspec/config.yaml
openspec/changes/<first-change>/
scripts/governance/check_env_level.py   (mechanical L1/L2 classification only)
README.md (short workflow section)
```

Do not generate Stage 0/Stage 1 briefs, a status source or the status generator. The first change can reference a short "current goal" in the proposal.

## Standard (default)

Use when:

- a real product that will grow over weeks;
- several changes are likely;
- real users or real data will appear at some point.

Generate light plus:

```text
docs/architecture.md (draft if missing)
docs/stages/stage-0-baseline.md
docs/stages/stage-1-<slice>-brief.md
docs/stages/stage-1-<slice>-change-map.md (when the Stage plans two or more changes)
docs/stages/stage-0/status.json           (state source, schema stage-status.v1)
docs/workflow/templates/stage-brief.md
docs/workflow/templates/traceability.md
docs/workflow/templates/change-map.md
docs/workflow/templates/stage-status.json
docs/workflow/templates/upstream-contract-freeze.md
scripts/governance/check_env_level.py
scripts/governance/verify_stage_status.py
scripts/governance/generate_status_docs.py
scripts/governance/run_all.py
scripts/governance/README.md
openspec/changes/<first-change>/traceability.md
```

The Stage brief defines scope/AC/exit; the change defines behavior; `status.json` holds the state. Do not duplicate requirements, and never hand-write a status block.

## Heavy

Use when:

- security, compliance, payments, healthcare, government data, or production infrastructure;
- evidence, audit trails or resource approvals are contractually required.

Generate standard plus:

- an environment/data authorization table in Stage 0 and the Stage brief (what may be touched, for what purpose, and what is out of bounds; it records boundaries, it is not a signature envelope);
- stricter evidence layers (static/contract, unit, integration, real-data, manual review);
- a report template or report path;
- rollback/incident/unknown-result handling in design when relevant.

Heavy adds evidence, not people: it still does not require an owner, reviewer or signer.

Do not generate a fake report before evidence exists. Leave the report path as a planned artifact.

## Rule of thumb

If you cannot explain why heavy is needed in one sentence, use standard. If the project has no users and no production data, use light.
