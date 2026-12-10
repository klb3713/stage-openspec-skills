# Contributing

Thanks for improving the Stage + OpenSpec skills.

## Ground rules

- The skill instructions are the product. Keep them concrete, trigger-oriented, and honest about what is not verified.
- The generated repository files are the rule source. A skill must not claim to be a second source of truth.
- Never add automatic approval, archive, commit, Stage exit, or production claims.
- Never add fake evidence, credentials, customer data, or project-specific absolute paths.
- A skill and the documents it generates must not require an owner, reviewer, approver, signer, deadline, SLA, WIP limit, CI run id, or a signed development-environment authorization envelope. In a change map, "owner" means the change that owns a path or capability.
- Governance script assets must be Python standard library only, generic, and free of project names. They must not weaken a check: no deleting assertions and no broadening skips to make a check pass.
- Keep OpenSpec compatibility at **2.1.0** and Node.js at **>= 22.20.0** unless the change explicitly raises the requirement and updates all docs. The skills pin 2.1.0 for installs and tolerate another installed version as long as the commands behave as documented.

## Add or change a skill

Each skill lives in `skills/<name>/` with a `SKILL.md` that starts with:

```yaml
---
name: <name>
description: <when to use, and when not to>
---
```

Optional supporting files:

```text
references/   # background, toolchain details, profiles
assets/       # templates copied or adapted into a target repository
```

Rules:

1. The directory name and frontmatter `name` must match.
2. The description must say both when to use the skill and when to hand off to another skill.
3. Local links in `SKILL.md` and `references/` must resolve from that file.
4. `assets/` may contain destination-relative links and `{{PLACEHOLDER}}` values; that is intentional.
5. Do not add a `scripts/` wrapper for OpenSpec. Use the official CLI.
6. Do not add project names, company names, or `/Users/...` paths to a reusable skill.
7. Keep `SKILL.md` in English. Append Chinese trigger phrases to the description and include a `Language policy` section; do not add a second translated `SKILL.md`.
8. Governance scripts live in `assets/governance/` and are copied into a target repository as `scripts/governance/`. Keep them standard-library Python, deterministic, and free of project names, network calls, and machine-specific paths.
9. Stage documents are lazy. A skill may create a one-page Stage brief only when a trigger fires (two or more changes for one outcome, a domain/capability or new security/data/public-API boundary, work spanning sessions, or an explicit request), and a mini change map only when changes overlap, run in parallel, or depend on each other. A single change never gets a Stage. Do not reintroduce a stage status source, a generated status block, a traceability matrix, a wave gate, or a gate runner: change state is OpenSpec task checkboxes and `openspec status --change <name>`, and delivery evidence lives in the brief's acceptance table.

## Validate

```bash
node scripts/check-skills.mjs
```

The check is dependency-free. It validates:

- frontmatter and name/directory agreement;
- required assets for `stage-openspec-init`;
- local links in skill instructions and references;
- accidental absolute paths or project-specific references.

Run it before opening a pull request. CI runs the same command on Node 22.

## Pull request checklist

- [ ] The change explains the user problem, not only the edited text.
- [ ] Skill descriptions still trigger at the right moment.
- [ ] `SKILL.md` remains English, with Chinese trigger phrases and a `Language policy`; generated documents follow the project language.
- [ ] Handoffs between `stage-openspec-init`, `stage-project-bootstrap`, and `stage-change-workflow` remain unambiguous.
- [ ] No skill or generated document requires an owner, reviewer, signer, deadline, SLA, WIP limit, CI run id, or authorization envelope; "owner" in a change map means the owning change.
- [ ] No red line can be classified below L2, and no assertion was deleted or skip broadened to pass a check.
- [ ] Stage documents appear only when a lazy trigger fires; no skill or template requires a stage status source, a generated status block, a traceability matrix, a wave gate, or a gate runner.
- [ ] Confirmations stay risk-triggered: red lines, changed scope/acceptance/lane, Stage-lite G0 and E, and one question before archive.
- [ ] No automatic approval, archive, commit, or Stage exit was added.
- [ ] Governance script assets stay standard-library Python, generic, and free of project names.
- [ ] No secret, real customer data, absolute path, or fake evidence was added.
- [ ] `node scripts/check-skills.mjs` passes.
- [ ] README / README.zh-CN / docs are updated when behavior changes.
- [ ] `CHANGELOG.md` has an entry for user-visible changes.

## Compatibility and versioning

- Keep the three skills usable together. A change to one may require a matching change to another.
- `0.x` releases may change skill instructions; pin a repository revision in projects that need stability.
- When raising the OpenSpec or Node requirement, update README, README.zh-CN, the toolchain reference, and CI in the same pull request.

## License

By contributing, you agree that your contribution is licensed under the MIT License in [`LICENSE`](LICENSE).
