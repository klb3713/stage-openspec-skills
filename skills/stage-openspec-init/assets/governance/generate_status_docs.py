#!/usr/bin/env python3
"""Generate documentation from the Stage status source of truth.

Source of truth: `<docs-dir>/stages/<stage>/status.json` (default `docs`).
Products: `<docs-dir>/stages/<stage>/STATUS.generated.md`, plus --sync, which
writes the same status block into every path listed in the status JSON field
`generated_targets` (brief / change map / README no longer carry hand-written
status, so there is nothing to drift). Paths in `generated_targets` are
repository-root relative.

Generated content depends only on status.json and contains no volatile input
such as the current date, so it can be compared byte for byte.

Usage:
    python3 scripts/governance/generate_status_docs.py --stage stage-1 --stdout
    python3 scripts/governance/generate_status_docs.py --stage stage-1 --sync
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# scripts/governance/<this file> -> two levels up is the repository root.
DEFAULT_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOCS_DIR = "docs"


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


def docs_rel(docs_dir: str, *parts: str) -> str:
    """POSIX path of a docs-relative location, for display inside generated text."""
    return "/".join([docs_dir.rstrip("/"), *parts])


def status_path(stage: str, root: Path, docs_dir: str) -> Path:
    return resolve_docs_dir(root, docs_dir) / "stages" / stage / "status.json"


def generated_path(stage: str, root: Path, docs_dir: str) -> Path:
    return resolve_docs_dir(root, docs_dir) / "stages" / stage / "STATUS.generated.md"


def load_status(stage: str, root: Path, docs_dir: str) -> dict:
    path = status_path(stage, root, docs_dir)
    if not path.is_file():
        raise ValueError(f"status source of truth not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def markers(stage: str) -> tuple[str, str]:
    return (
        f"<!-- BEGIN STATUS.GENERATED ({stage}) -->",
        f"<!-- END STATUS.GENERATED ({stage}) -->",
    )


def check_target_rel(rel: str) -> None:
    """generated_targets entries must be repository-root relative and stay inside it."""
    path = Path(rel)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(
            f"generated_targets entry must be a repository-root relative path: {rel}"
        )


def block_text(stage: str, status: dict, docs_dir: str) -> str:
    """The status block injected into documents; compact, for byte comparison."""
    start, end = markers(stage)
    gates = status.get("gates", [])
    machine = ", ".join(f"{g['id']}={g.get('state')}" for g in gates if g.get("kind") == "machine") or "—"
    human = ", ".join(f"{g['id']}={g.get('state')}" for g in gates if g.get("kind") == "human") or "—"
    open_decisions = [d for d in status.get("decisions", []) if d.get("status") == "open"]
    deferred = status.get("deferred", [])
    baseline = status.get("evidence_baseline", {})
    clean = "clean" if baseline.get("clean_tree") else "dirty"
    source = docs_rel(docs_dir, "stages", stage, "status.json")
    generated = docs_rel(docs_dir, "stages", stage, "STATUS.generated.md")
    lines = [
        start,
        f"> Governance status (generated, do not edit by hand; source of truth "
        f"`{source}`): state={status.get('state')} | machine[{machine}] | human[{human}] | "
        f"open decisions={len(open_decisions)} | deviations={len(status.get('deviations', []))} | "
        f"deferred={len(deferred)} | evidence baseline={clean}",
        f"> Generate with: `python3 scripts/governance/generate_status_docs.py --stage {stage} --sync`; "
        f"full status in [STATUS.generated.md]({generated}).",
        end,
    ]
    return "\n".join(lines)


def full_markdown(stage: str, status: dict, docs_dir: str) -> str:
    block = block_text(stage, status, docs_dir)
    source = docs_rel(docs_dir, "stages", stage, "status.json")
    out = [block, "", f"# {status.get('title', stage)} governance status (generated)", ""]
    out += [
        f"- Generate with: `python3 scripts/governance/generate_status_docs.py --stage {stage} --sync`",
        f"- Source of truth: `{source}` (schema `{status.get('schema_version')}`)",
        f"- State: `{status.get('state')}`",
        f"- Task checklist source: `{status.get('tasks_source')}` (this file does not copy checkmarks)",
        f"- Acceptance criteria source: `{status.get('acceptance_criteria_source')}`",
        "",
        "## Gates (machine gates are recorded by scripts or CI; the human gates G0 and E are confirmed by the user)",
        "",
        "| Gate | Kind | State | Evidence |",
        "| --- | --- | --- | --- |",
    ]
    for gate in status.get("gates", []):
        detail = gate.get("evidence") or gate.get("signer") or "—"
        out.append(f"| {gate['id']} | {gate.get('kind')} | {gate.get('state')} | {detail} |")
    out += ["", "## Upstream contracts / deferred / decisions", ""]
    for item in status.get("upstream_contracts", []):
        out.append(
            f"- upstream `{item.get('capability')}`: {item.get('state')}; "
            f"successor `{item.get('successor_change')}`; {item.get('note', '')}"
        )
    for item in status.get("deferred", []):
        out.append(
            f"- deferred `{item.get('id')}`: {item.get('what')} -> `{item.get('successor_change')}`"
        )
    for item in status.get("decisions", []):
        if item.get("status") == "open":
            out.append(f"- open decision `{item.get('id')}`: {item.get('question')}")
    out += ["", "## Deviations and evidence baseline", ""]
    for item in status.get("deviations", []):
        out.append(f"- `{item.get('id')}`: {item.get('what')} (accepted={item.get('accepted')})")
    baseline = status.get("evidence_baseline", {})
    out.append(
        f"- evidence baseline: commit `{baseline.get('commit_sha')}`, "
        f"clean tree={baseline.get('clean_tree')}; {baseline.get('notes', '')}"
    )
    out += ["", "## Downstream (may start in parallel once the contract is frozen)", ""]
    for item in status.get("downstream", []):
        out.append(
            f"- `{item.get('stage')}`: start_allowed={item.get('start_allowed')}, "
            f"blocks_on_archive={item.get('blocks_on_archive')}"
        )
    return "\n".join(out) + "\n"


def sync_targets(stage: str, status: dict, block: str, root: Path) -> list[str]:
    start, end = markers(stage)
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    changed: list[str] = []
    for rel in status.get("generated_targets", []):
        check_target_rel(rel)
        path = root / rel
        if not path.is_file():
            raise ValueError(f"file listed in generated_targets does not exist: {rel}")
        text = path.read_text(encoding="utf-8")
        if start not in text or end not in text:
            raise ValueError(f"{rel} lacks the {start} / {end} placeholder markers; refusing to insert silently")
        new_text, count = pattern.subn(lambda _m: block, text, count=1)
        if count != 1:
            raise ValueError(f"{rel} status block markers are not paired")
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
        changed.append(rel)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Stage status documentation")
    parser.add_argument("--stage", required=True, help="Stage directory name, e.g. stage-1")
    parser.add_argument("--stdout", action="store_true", help="print the full Markdown, write nothing")
    parser.add_argument("--sync", action="store_true", help="sync the status block into generated_targets")
    parser.add_argument("--docs-dir", default=DEFAULT_DOCS_DIR,
                        help=f"docs directory relative to the repository root (default: {DEFAULT_DOCS_DIR})")
    parser.add_argument("--root", help="repository root override (default: two levels above this script)")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    try:
        status = load_status(args.stage, root, args.docs_dir)
        document = full_markdown(args.stage, status, args.docs_dir)
        if args.stdout:
            print(document, end="")
            return 0
        target = generated_path(args.stage, root, args.docs_dir)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document, encoding="utf-8")
        print(f"generated: {docs_rel(args.docs_dir, 'stages', args.stage, 'STATUS.generated.md')}")
        if args.sync:
            for rel in sync_targets(args.stage, status, block_text(args.stage, status, args.docs_dir), root):
                print(f"status block synced: {rel}")
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
