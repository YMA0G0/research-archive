#!/usr/bin/env python
"""tools/source_manifest.py -- a SOURCE-ONLY change gate.

Why this exists
---------------
The live dashboard rewrites ``runs/<run>/live/gpu.json`` every 5 s and
``status.txt`` on every poll; a training run writes checkpoints and probability
maps for hours. A whole-tree "did anything change?" check therefore never
passes while the pipeline is running, and it cannot tell a regenerated binary
apart from a real edit.

This tool hashes SOURCE ONLY:

    skiplab/**   tools/**   tests/**   configs/**   analysis/**
    runs/*/results/REPORT_*      (published reports)
    runs/*/results/PREREG_*      (pre-registrations)

Explicitly EXCLUDED: ``runs/*/live/``, ``runs/*/checkpoints/``,
``runs/*/probs/``, ``__pycache__/``, ``*.pyc``, and every other run artifact
(per-lesion CSVs, probe JSONs, figures) which are outputs rather than source.

Usage
-----
    python tools/source_manifest.py --record
        Write the baseline. Refuses to overwrite unless --force.

    python tools/source_manifest.py --verify
        Compare the working tree against the baseline. Prints a diff list
        (added / modified / removed) and exits 1 if anything differs.

    python tools/source_manifest.py --verify --expect a.py b/c.py
        Same, but additionally asserts that the set of changed paths is a
        subset of the declared ones. Exits 2 if an undeclared file changed.
        This is the per-phase check: a phase may change only what it declares.

    python tools/source_manifest.py --diff
        Print the diff without a non-zero exit (for reporting).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "runs" / "_source_manifest.json"

SOURCE_DIRS = ("skiplab", "tools", "tests", "configs", "analysis")
# EXCLUDED directory NAMES, but only under runs/<run>/. The check is
# path-anchored on purpose: a bare part-name test also swallowed
# skiplab/live/ -- the dashboard's own SOURCE -- which then went untracked by
# the gate. Same bug class as run.py sitting outside the source dirs.
RUN_EXCLUDE_PARTS = {"live", "checkpoints", "probs"}
EXCLUDE_PARTS = {"__pycache__", "_source_manifest.json"}


def _excluded(rel: Path) -> bool:
    parts = rel.parts
    if any(p in EXCLUDE_PARTS for p in parts):
        return True
    return bool(parts) and parts[0] == "runs" and any(p in RUN_EXCLUDE_PARTS for p in parts)
PUBLISHED_PREFIXES = ("REPORT_", "PREREG_")


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_source_files(root: Path = ROOT):
    """Yield repo-relative paths of every source file, sorted, stable."""
    out = []
    for d in SOURCE_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            if _excluded(rel):
                continue
            if p.suffix in (".pyc", ".pyo"):
                continue
            out.append(rel.as_posix())

    # Root-level modules are source too: run.py is the pipeline entry point and
    # a silent edit to it must still trip the gate.
    for p in sorted(root.glob("*.py")):
        out.append(p.relative_to(root).as_posix())

    runs = root / "runs"
    if runs.is_dir():
        for p in runs.glob("*/results/*"):
            if not p.is_file():
                continue
            if not p.name.startswith(PUBLISHED_PREFIXES):
                continue
            rel = p.relative_to(root)
            if _excluded(rel):
                continue
            if p.suffix not in (".md", ".json"):
                continue
            out.append(rel.as_posix())

    # keep the manifest itself out of its own hash set
    relman = DEFAULT_MANIFEST.relative_to(root).as_posix()
    return sorted(x for x in set(out) if x != relman)


def build(root: Path = ROOT) -> dict:
    files = {}
    for rel in iter_source_files(root):
        p = root / rel
        try:
            files[rel] = _sha256(p)
        except OSError as exc:
            print(f"WARN: cannot hash {rel}: {exc}", file=sys.stderr)
    return {
        "schema": 1,
        "source_dirs": list(SOURCE_DIRS),
        "published_prefixes": list(PUBLISHED_PREFIXES),
        "n_files": len(files),
        "files": files,
    }


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def diff(base: dict, cur: dict) -> dict:
    bf, cf = base.get("files", {}), cur.get("files", {})
    added = sorted(set(cf) - set(bf))
    removed = sorted(set(bf) - set(cf))
    modified = sorted(k for k in set(bf) & set(cf) if bf[k] != cf[k])
    return {"added": added, "modified": modified, "removed": removed}


def _print_diff(d: dict) -> None:
    total = sum(len(d[k]) for k in ("added", "modified", "removed"))
    if total == 0:
        print("SOURCE MANIFEST: no source changes")
        return
    print(f"SOURCE MANIFEST DIFF ({total} changed)")
    for kind in ("added", "modified", "removed"):
        for f in d[kind]:
            print(f"  {kind.upper():<9} {f}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--record", action="store_true", help="write the baseline manifest")
    ap.add_argument("--force", action="store_true", help="allow --record to overwrite")
    ap.add_argument("--verify", action="store_true", help="diff working tree vs baseline")
    ap.add_argument("--diff", action="store_true", help="print the diff, always exit 0")
    ap.add_argument("--expect", nargs="*", default=None,
                    help="declared paths; any change outside this set exits 2")
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    a = ap.parse_args(argv)

    man = Path(a.manifest)
    cur = build()

    if a.record:
        if man.exists() and not a.force:
            print(f"ERROR: {man} already exists; pass --force to overwrite", file=sys.stderr)
            return 1
        man.parent.mkdir(parents=True, exist_ok=True)
        cur["recorded_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        tmp = man.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cur, indent=1, sort_keys=True))
        os.replace(tmp, man)
        print(f"recorded {cur['n_files']} source files -> {man}")
        return 0

    if not man.exists():
        print(f"ERROR: no baseline at {man}; run --record first", file=sys.stderr)
        return 1

    base = load(man)
    d = diff(base, cur)

    if a.diff:
        _print_diff(d)
        return 0

    if a.verify:
        _print_diff(d)
        if a.expect is not None:
            allowed = set(a.expect)
            changed = set(d["added"]) | set(d["modified"]) | set(d["removed"])
            unexpected = sorted(changed - allowed)
            allowed_but_unchanged = sorted(allowed - changed)
            if allowed_but_unchanged:
                print("\nDECLARED BUT UNCHANGED (harmless, but check the work landed):")
                for f in allowed_but_unchanged:
                    print(f"  ?          {f}")
            if unexpected:
                print(f"\nUNDECLARED SOURCE CHANGES ({len(unexpected)}):", file=sys.stderr)
                for f in unexpected:
                    print(f"  !          {f}", file=sys.stderr)
                print("\nGATE FAIL: a phase may change only the files it declares.",
                      file=sys.stderr)
                return 2
            print(f"\nGATE OK: {len(changed)} change(s), all declared")
            return 0
        return 1 if (d["added"] or d["modified"] or d["removed"]) else 0

    _print_diff(d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())