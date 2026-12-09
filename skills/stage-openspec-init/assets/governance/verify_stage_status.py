#!/usr/bin/env python3
"""Verify the Stage status source of truth and the governance rules (solo profile).

Usage:
    python3 scripts/governance/verify_stage_status.py --stage stage-1 [--check-docs] [--gate G1-M] [--strict] [--json]
    python3 scripts/governance/verify_stage_status.py --self-test

Exit codes: 0 = no errors (warnings do not block by default); 1 = errors found;
3 = configuration error.

Only zero-cost checks that prevent real accidents are kept:
  - status.json is internally consistent (schema / stage / gate kind)
  - a deferred item must name its successor change; an upstream contract marked
    UNSPECIFIED must name its successor change
  - a downstream stage must not treat "upstream archived" as a start precondition
  - generated documents match status.json byte for byte (--check-docs)
  - evidence baseline: checkpoint commit + clean working tree (hard assertion
    only with --gate)

Removed for the solo profile: authorization envelopes and AUTH_* checks,
owner / reviewer / signer requirements, deadline / SLA / WIP time boxes / open
decision caps, mandatory ci_run_id.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# scripts/governance/<this file> -> two levels up is the repository root.
DEFAULT_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOCS_DIR = "docs"
SCRIPT_DIR = Path(__file__).resolve().parent
GENERATOR = SCRIPT_DIR / "generate_status_docs.py"


def resolve_root(explicit: str | None) -> Path:
    """Repository root: --root when given, otherwise two levels above this file."""
    return Path(explicit).resolve() if explicit else DEFAULT_REPO_ROOT


def resolve_docs_dir(root: Path, docs_dir: str) -> Path:
    """Docs directory under the repository root; must stay inside the root."""
    path = Path(docs_dir)
    if path.is_absolute():
        raise ValueError(f"--docs-dir must be relative to the repository root: {docs_dir}")
    resolved = (root / path).resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        raise ValueError(f"--docs-dir escapes the repository root: {docs_dir}") from None
    return resolved


def status_path(stage: str, root: Path, docs_dir: str) -> Path:
    return resolve_docs_dir(root, docs_dir) / "stages" / stage / "status.json"


def load_status(stage: str, root: Path, docs_dir: str) -> dict:
    path = status_path(stage, root, docs_dir)
    if not path.is_file():
        raise ValueError(f"status source of truth not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def check_status(stage: str, status: dict, *, root: Path, docs_dir: str,
                 check_docs: bool, gate: str | None, strict: bool,
                 today: dt.date) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    summary: dict = {}

    # 0. schema
    if status.get("schema_version") != "stage-status.v1":
        errors.append("SCHEMA_VERSION: stage-status.v1 is required")
    if status.get("stage") != stage:
        errors.append("STAGE_MISMATCH: status.json stage does not match its directory name")

    # 1. Gates: a machine gate must not be signed off by a person instead of a CI
    #    record; a gate marked pass should carry evidence.
    gates = status.get("gates", [])
    for item in gates:
        gid, kind, state = item.get("id"), item.get("kind"), item.get("state")
        if kind == "machine" and item.get("signer"):
            errors.append(f"GATE_KIND: {gid} is a machine gate and must not be signed off by a person")
        if state == "pass" and not item.get("evidence") and not item.get("signer"):
            warnings.append(f"GATE_EVIDENCE_THIN: {gid} is marked pass but has neither evidence nor signer")
    summary["gates"] = {g.get("id"): g.get("state") for g in gates}

    # 2. A deferred item must be taken over by something (no owner / deadline required)
    for item in status.get("deferred", []):
        for key in ("id", "what", "successor_change"):
            if not item.get(key):
                errors.append(f"DEFERRED_INCOMPLETE: {item.get('id', '?')} is missing {key}")
        if item.get("status") != "deferred":
            errors.append(f"DEFERRED_STATUS: {item.get('id')} must have status deferred")

    # 3. Decisions are recorded only: no owner / deadline / SLA
    summary["open_decisions"] = len(
        [d for d in status.get("decisions", []) if d.get("status") == "open"]
    )
    summary["deferred"] = len(status.get("deferred", []))

    # 4. Downstream decoupling: archiving must not be a start precondition
    for item in status.get("downstream", []):
        if item.get("blocks_on_archive") is True:
            errors.append(f"DOWNSTREAM_BLOCKED: {item.get('stage')} still requires the upstream archive to start")
        if item.get("start_allowed") and not item.get("depends_on_contract_freeze"):
            warnings.append(f"DOWNSTREAM_CONTRACT_UNFROZEN: {item.get('stage')} does not declare a frozen interface contract")

    # 5. An upstream capability that is not specified must not reach the AC silently
    for item in status.get("upstream_contracts", []):
        if item.get("state") == "UNSPECIFIED" and not item.get("successor_change"):
            errors.append(f"UPSTREAM_UNSPECIFIED: {item.get('capability')} has no successor change")

    # 6. Evidence baseline: hard assertion only with --gate (no ci_run_id required)
    baseline = status.get("evidence_baseline", {})
    summary["baseline_clean"] = baseline.get("clean_tree")
    if gate:
        if baseline.get("require_clean_tree") and not baseline.get("commit_sha"):
            errors.append("BASELINE_NO_COMMIT: evidence baseline has no commit_sha")
        try:
            dirty = subprocess.run(
                ["git", "status", "--porcelain"], cwd=root,
                capture_output=True, text=True, check=True,
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError) as exc:
            dirty = f"<cannot determine: {exc}>"
        if dirty:
            errors.append(f"BASELINE_DIRTY_TREE: working tree is not clean, {gate} must not pass (checkpoint commit first)")
        if baseline.get("clean_tree") is True and dirty:
            errors.append("BASELINE_STATUS_LIE: status.json claims clean_tree=true but the working tree is dirty")

    # 7. Document status == status.json
    if check_docs:
        generated = status_path(stage, root, docs_dir).parent / "STATUS.generated.md"
        try:
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--stage", stage, "--stdout",
                 "--root", str(root), "--docs-dir", docs_dir],
                capture_output=True, text=True, check=True,
            )
            expected = result.stdout
        except (OSError, subprocess.CalledProcessError) as exc:
            errors.append(f"DOC_GENERATOR_FAILED: {exc}")
            expected = None
        if expected is not None:
            if not generated.is_file() or generated.read_text(encoding="utf-8") != expected:
                errors.append("DOC_GENERATED_STALE: STATUS.generated.md does not match status.json, run --sync")
            start = f"<!-- BEGIN STATUS.GENERATED ({stage}) -->"
            end = f"<!-- END STATUS.GENERATED ({stage}) -->"
            if start in expected and end in expected:
                block = expected[expected.index(start):expected.index(end) + len(end)]
            else:
                errors.append("DOC_BLOCK_MISSING: generator output contains no status block markers")
                block = ""
            for rel in status.get("generated_targets", []):
                rel_path = Path(rel)
                if rel_path.is_absolute() or ".." in rel_path.parts:
                    errors.append(f"DOC_TARGET_PATH: {rel} must be a repository-root relative path")
                    continue
                target = root / rel
                if not target.is_file():
                    errors.append(f"DOC_TARGET_MISSING: {rel}")
                    continue
                text = target.read_text(encoding="utf-8")
                if text.count(start) != 1 or text.count(end) != 1:
                    errors.append(f"DOC_MARKER_MISSING: {rel} lacks exactly one pair of status block markers")
                elif block not in text:
                    errors.append(f"DOC_STATUS_DRIFT: status block in {rel} differs from status.json, run --sync")

    if strict and warnings:
        errors.extend(f"STRICT_WARNING: {w}" for w in warnings)
    summary["errors"] = len(errors)
    summary["warnings"] = len(warnings)
    return errors, warnings, summary


def self_test() -> int:
    good = {
        "schema_version": "stage-status.v1",
        "stage": "self-test",
        "state": "approved",
        "started_at": dt.date.today().isoformat(),
        "gates": [{"id": "G1-M", "kind": "machine", "state": "pass", "evidence": "CI"},
                  {"id": "G1-H", "kind": "human", "state": "pending", "signer": None}],
        "decisions": [], "deferred": [], "generated_targets": [],
        "downstream": [], "upstream_contracts": [],
        "evidence_baseline": {"commit_sha": "abc", "ci_run_id": None,
                              "require_clean_tree": True, "clean_tree": True},
    }
    failures = []

    # The self-test must not depend on the repository it happens to live in, so it
    # runs against a throwaway root: `git status --porcelain` there cannot succeed,
    # which is fine because each case only asserts its own expected error code.
    sandbox = Path(tempfile.mkdtemp(prefix="gov-self-test-"))

    def run(name: str, mutate, expect_error: str | None, *, gate: str | None = None):
        status = json.loads(json.dumps(good))
        mutate(status)
        errors, _warnings, _ = check_status("self-test", status, root=sandbox,
                                            docs_dir=DEFAULT_DOCS_DIR, check_docs=False,
                                            gate=gate, strict=False, today=dt.date.today())
        codes = [e.split(":")[0] for e in errors]
        ok = (expect_error in codes) if expect_error else not codes
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: errors={codes}")
        if not ok:
            failures.append(name)

    try:
        run("valid status", lambda s: None, None)
        run("machine gate signed off by a person",
            lambda s: s["gates"][0].update(signer="someone"), "GATE_KIND")
        run("deferred item without successor change", lambda s: s["deferred"].append(
            {"id": "X", "what": "w", "status": "deferred"}), "DEFERRED_INCOMPLETE")
        run("deferred item with wrong status", lambda s: s["deferred"].append(
            {"id": "X", "what": "w", "successor_change": "c", "status": "done"}), "DEFERRED_STATUS")
        run("unspecified upstream without successor", lambda s: s["upstream_contracts"].append(
            {"capability": "example-capability", "state": "UNSPECIFIED"}), "UPSTREAM_UNSPECIFIED")
        run("downstream blocked by archive", lambda s: s["downstream"].append(
            {"stage": "stage-2", "start_allowed": False, "blocks_on_archive": True,
             "depends_on_contract_freeze": True}), "DOWNSTREAM_BLOCKED")
        run("evidence baseline without commit", lambda s: s["evidence_baseline"].update(commit_sha=None),
            "BASELINE_NO_COMMIT", gate="G1-M")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)

    total = 7
    print(f"\nself-test: {total - len(failures)}/{total} passed")
    return 0 if not failures else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the Stage status source of truth and governance rules (solo profile)")
    parser.add_argument("--stage", default="stage-1", help="Stage directory name (default: stage-1)")
    parser.add_argument("--check-docs", action="store_true",
                        help="verify generated documents and status blocks are consistent")
    parser.add_argument("--docs-only", action="store_true",
                        help="with --check-docs: report DOC_* errors only")
    parser.add_argument("--gate", help="add the evidence baseline hard assertions for this gate, e.g. G1-M")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures too")
    parser.add_argument("--docs-dir", default=DEFAULT_DOCS_DIR,
                        help=f"docs directory relative to the repository root (default: {DEFAULT_DOCS_DIR})")
    parser.add_argument("--root", help="repository root override (default: two levels above this script)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    root = resolve_root(args.root)
    try:
        status = load_status(args.stage, root, args.docs_dir)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"CONFIG_ERROR: {exc}", file=sys.stderr)
        return 3

    errors, warnings, summary = check_status(
        args.stage, status, root=root, docs_dir=args.docs_dir,
        check_docs=args.check_docs, gate=args.gate, strict=args.strict,
        today=dt.date.today(),
    )
    if args.docs_only:
        errors = [e for e in errors if e.startswith("DOC_")]
        warnings = []
        summary["errors"] = len(errors)
        summary["warnings"] = 0
        summary["scope"] = "docs-only"
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "summary": summary},
                         ensure_ascii=False, indent=2))
    else:
        print(f"=== verify_stage_status --stage {args.stage} "
              f"--check-docs={args.check_docs} --gate={args.gate} ===")
        for w in warnings:
            print(f"  WARN  {w}")
        for e in errors:
            print(f"  ERROR {e}")
        print(f"  summary: {len(errors)} errors / {len(warnings)} warnings; {summary}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
