#!/usr/bin/env python3
"""One-command governance gate self-check.

    python3 scripts/governance/run_all.py [--stage stage-1] [--gate G1-M] [--strict]
                                         [--docs-dir docs] [--root <repo root>]

Two kinds of result, so that real drift in the repository is not mistaken for a
broken governance tool:

- Tool self-checks (hard failure): classification self-test, status verifier
  self-test, status document generation + sync, docs consistency recheck. These
  only exercise the scripts in this directory and their generated output; any
  failure exits 1.
- Repository state (reported finding): verification of the status source of
  truth. It deliberately blocks an uncommitted baseline, an unspecified upstream
  contract, downstream coupling to archiving, and similar real problems. These
  are printed as FINDING and do not affect the exit code unless --strict is
  given or CI=true.

It starts no services, connects to no database, and changes no product code; it
only rewrites the generated status block.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
# scripts/governance/<this file> -> two levels up is the repository root.
DEFAULT_REPO_ROOT = SCRIPT_DIR.parents[1]
DEFAULT_DOCS_DIR = "docs"


def resolve_root(explicit: str | None) -> Path:
    return Path(explicit).resolve() if explicit else DEFAULT_REPO_ROOT


def run(label: str, args: list[str], root: Path) -> tuple[bool, str]:
    print(f"\n--- {label} ---")
    proc = subprocess.run([sys.executable] + args, cwd=root, text=True,
                          capture_output=True)
    out = (proc.stdout or "").rstrip()
    err = (proc.stderr or "").rstrip()
    if out:
        print(out)
    if err:
        print(err, file=sys.stderr)
    ok = proc.returncode == 0
    print(f"    exit={proc.returncode} ({'PASS' if ok else 'FAIL'})")
    return ok, "\n".join(x for x in (out, err) if x)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="One-command governance gate self-check")
    parser.add_argument("--stage", default="stage-1", help="Stage directory name (default: stage-1)")
    parser.add_argument("--gate", help="add the evidence baseline hard assertions for this gate, e.g. G1-M")
    parser.add_argument("--strict", action="store_true",
                        help="escalate repository FINDING to failure (CI=true is equivalent)")
    parser.add_argument("--docs-dir", default=DEFAULT_DOCS_DIR,
                        help=f"docs directory relative to the repository root (default: {DEFAULT_DOCS_DIR})")
    parser.add_argument("--root", help="repository root override (default: two levels above this script)")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    strict = args.strict or os.environ.get("CI", "").lower() in {"1", "true", "yes"}
    root_args = ["--root", str(root)]
    # check_env_level.py resolves no docs path, so it takes --root only.
    common = root_args + ["--docs-dir", args.docs_dir]

    tooling: dict[str, bool] = {}
    repository: dict[str, bool] = {}

    ok, _ = run("classification self-test",
                [str(SCRIPT_DIR / "check_env_level.py"), "--self-test"] + root_args, root)
    tooling["classification self-test"] = ok
    ok, _ = run("status verifier self-test",
                [str(SCRIPT_DIR / "verify_stage_status.py"), "--self-test"] + common, root)
    tooling["status verifier self-test"] = ok

    status_cmd = [str(SCRIPT_DIR / "verify_stage_status.py"), "--stage", args.stage] + common
    if args.gate:
        status_cmd += ["--gate", args.gate]
    ok, _ = run("status verification (repository state)", status_cmd, root)
    repository["status verification"] = ok

    ok, _ = run("generate and sync status docs",
                [str(SCRIPT_DIR / "generate_status_docs.py"), "--stage", args.stage, "--sync"] + common,
                root)
    tooling["generate and sync status docs"] = ok
    ok, _ = run("docs consistency recheck",
                [str(SCRIPT_DIR / "verify_stage_status.py"), "--stage", args.stage,
                 "--check-docs", "--docs-only"] + common, root)
    tooling["docs consistency recheck"] = ok

    print("\n=== tool self-checks (hard) ===")
    for label, ok in tooling.items():
        print(f"  {'PASS' if ok else 'FAIL'}  {label}")
    print("\n=== repository state (governance findings, not tool failures) ===")
    for label, ok in repository.items():
        print(f"  {'PASS' if ok else 'FINDING'}  {label}")

    tool_failed = [k for k, v in tooling.items() if not v]
    findings = [k for k, v in repository.items() if not v]
    print(f"\n  tool self-checks {len(tooling) - len(tool_failed)}/{len(tooling)} passed; "
          f"governance findings {len(findings)}"
          f"{(' (strict: treated as failure)' if findings and strict else ' (reported by default)')}")
    if tool_failed:
        print("  tool failure: " + ", ".join(tool_failed), file=sys.stderr)
    if findings:
        print("  to resolve: see the ERROR lines above; do not delete assertions to make them pass.")
    return 1 if tool_failed or (strict and findings) else 0


if __name__ == "__main__":
    sys.exit(main())
