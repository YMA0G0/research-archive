#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

REQUIRED_COLS = [
    "path","file_type","research_line","classification","description","provenance",
    "sha256","license_status","redistribution_status","review_notes"
]
ALLOWED_CLASS = {"INCLUDE","EXCLUDE","HOLD","REVIEW"}
ALLOWED_FILE_TYPE = {"markdown","python","yaml","json","toml","csv","cff","text","script","other"}
ALLOWED_RESEARCH_LINE = {"pdo_lesion","skiplab","pdov3","synthetic_exp_lessio","tools","tests","docs","release_metadata","scripts","reports"}
ALLOWED_REDIST = {
    "author_authored_release_included","third_party_verified","restricted_excluded",
    "permission_unresolved_excluded","not_applicable"
}
REQUIRED_DOCS = [
    "README.md","ARCHIVE_SCOPE.md","RESEARCH_STATUS.md","RESEARCH_MAP.md","METHODOLOGY.md",
    "REPRODUCIBILITY.md","SCIENTIFIC_LIMITATIONS.md","DATASET_POLICY.md","REDISTRIBUTION_STATUS.md",
    "LICENSE_STATUS.md","CHANGELOG.md","CITATION.cff","MANIFEST.csv","MANIFEST_SCHEMA.md",
    "REMEDIATION_LEDGER.csv","RELEASE_AUDIT_REPORT.md","PUBLICATION_REPORT.md"
]
def _sensitive_patterns():
    # Construct patterns without embedding raw sensitive literals in release files.
    parts = [
        "/home/" + r"(?!USER\b)[A-Za-z0-9_.-]+",  # local home paths (allow neutral /home/USER placeholder)
        "/data/" + r"(?:projects|datasets)/[A-Za-z0-9_./-]+",
        "/tmp/" + r"opencode/[A-Za-z0-9_./-]+",
        r"\bMets" + r"_\d{3}\b",
        "AKIA" + "[0-9A-Z]{16}",
        "-----BEGIN (?:RSA|OPENSSH|EC) PRIVATE KEY-----",
        "ghp_" + "[A-Za-z0-9]{20,}",
    ]
    return [re.compile(x) for x in parts]

SENSITIVE_PATTERNS = _sensitive_patterns()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def is_under(root: Path, p: Path) -> bool:
    try:
        p.resolve().relative_to(root.resolve())
        return True
    except Exception:
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    args = ap.parse_args()
    root = Path(args.root).resolve()
    errors = []
    warnings = []

    # required docs
    for d in REQUIRED_DOCS:
        if not (root / d).exists():
            errors.append(f"missing required doc: {d}")

    manifest = root / 'MANIFEST.csv'
    public_manifest = root / 'PUBLIC_RELEASE_MANIFEST.csv'
    if not manifest.exists():
        errors.append('MANIFEST.csv missing')
        print('FAIL')
        for e in errors: print('ERROR:', e)
        return 2
    if not public_manifest.exists():
        errors.append('PUBLIC_RELEASE_MANIFEST.csv missing')

    rows = []
    with manifest.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != REQUIRED_COLS:
            errors.append(f"manifest header mismatch: {reader.fieldnames}")
        for i, row in enumerate(reader, start=2):
            if row is None:
                errors.append(f"manifest row {i}: empty")
                continue
            if len(row) != len(REQUIRED_COLS):
                errors.append(f"manifest row {i}: wrong column count {len(row)}")
            rows.append((i, row))

    seen = set()
    manifest_paths = set()
    for i, row in rows:
        p = (row.get('path') or '').strip()
        if not p:
            errors.append(f"manifest row {i}: empty path")
            continue
        if p in seen:
            errors.append(f"manifest row {i}: duplicate path {p}")
        seen.add(p)
        manifest_paths.add(p)
        if p.startswith('/') or p.startswith('./') or '..' in Path(p).parts:
            errors.append(f"manifest row {i}: invalid path {p}")
        cls = (row.get('classification') or '').strip()
        if cls not in ALLOWED_CLASS:
            errors.append(f"manifest row {i}: invalid classification {cls} for {p}")
        if cls != 'INCLUDE':
            errors.append(f"manifest row {i}: public manifest contains non-INCLUDE row {p}={cls}")
        ft = (row.get('file_type') or '').strip()
        if ft not in ALLOWED_FILE_TYPE:
            errors.append(f"manifest row {i}: invalid file_type {ft} for {p}")
        rl = (row.get('research_line') or '').strip()
        if rl not in ALLOWED_RESEARCH_LINE:
            errors.append(f"manifest row {i}: invalid research_line {rl} for {p}")
        rs = (row.get('redistribution_status') or '').strip()
        if rs not in ALLOWED_REDIST:
            errors.append(f"manifest row {i}: invalid redistribution_status {rs} for {p}")
        sha = (row.get('sha256') or '').strip()
        if not re.fullmatch(r'[0-9a-f]{64}', sha):
            errors.append(f"manifest row {i}: invalid sha256 for {p}")
        fpath = root / p
        if not fpath.exists() or not fpath.is_file():
            errors.append(f"manifest row {i}: missing file {p}")
            continue
        if fpath.is_symlink():
            errors.append(f"manifest row {i}: symlink not allowed {p}")
            if not is_under(root, fpath.resolve()):
                errors.append(f"manifest row {i}: symlink escapes root {p}")
        actual = sha256_file(fpath)
        if sha != actual:
            errors.append(f"manifest row {i}: sha256 mismatch for {p} manifest={sha} actual={actual}")

    # filesystem coverage
    actual_files = []
    for p in sorted(root.rglob('*')):
        if p.is_dir():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.startswith('.git/'):
            continue
        actual_files.append(rel)
    actual_set = set(actual_files)
    exempt = {'MANIFEST.csv', 'PUBLIC_RELEASE_MANIFEST.csv'}
    for rel in sorted((actual_set - manifest_paths) - exempt):
        errors.append(f"unexpected file not in manifest: {rel}")
    for rel in sorted(manifest_paths - actual_set):
        errors.append(f"manifest path missing on filesystem: {rel}")
    for rel in sorted(exempt & manifest_paths):
        errors.append(f"manifest should not list itself: {rel}")

    # public manifest equality check
    if public_manifest.exists():
        a = manifest.read_bytes()
        b = public_manifest.read_bytes()
        if a != b:
            errors.append('PUBLIC_RELEASE_MANIFEST.csv is not byte-identical to MANIFEST.csv')

    # sensitive scan (content)
    for rel in actual_files:
        p = root / rel
        try:
            data = p.read_bytes()
        except Exception as e:
            errors.append(f"cannot read {rel}: {e}")
            continue
        # text-ish scan
        try:
            text = data.decode('utf-8')
        except Exception:
            text = None
        if text is not None:
            for pat in SENSITIVE_PATTERNS:
                m = pat.search(text)
                if m:
                    # allow redacted placeholders in docs? no, patterns target real strings
                    errors.append(f"sensitive pattern {pat.pattern!r} in {rel}: {m.group(0)[:80]}")

    # broken local markdown links (simple)
    link_re = re.compile(r'\[[^\]]+\]\(([^)]+)\)')
    for rel in actual_files:
        if not rel.endswith('.md'):
            continue
        text = (root/rel).read_text(encoding='utf-8', errors='ignore')
        for target in link_re.findall(text):
            target = target.strip()
            if not target or target.startswith('http://') or target.startswith('https://') or target.startswith('mailto:') or target.startswith('#'):
                continue
            target = target.split('#',1)[0]
            if not target:
                continue
            if target.startswith('<') and target.endswith('>'):
                target = target[1:-1]
            p = (root / rel).parent / target
            if not p.exists():
                # allow code-span-like false positives? record warning
                warnings.append(f"possible broken link in {rel}: {target}")

    report = {
        'root': str(root),
        'manifest_rows': len(rows),
        'actual_files': len(actual_files),
        'errors': errors,
        'warnings': warnings,
        'ok': len(errors) == 0,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == '__main__':
    raise SystemExit(main())
