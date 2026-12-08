# Public Repository Status Report

## Repository

- URL: https://github.com/YMA0G0/research-archive
- Visibility: Public
- Default branch: `master`
- Snapshot date: 2026-12-08
- Release tag: `v0.1.0` (tag presence is not a GitHub Release or DOI)

## Scope

This repository is a curated archival snapshot. It is not the complete private research archive. WSG source/results and the separate literature-review collection are not included. BrainMetShare images, masks, patient identifiers, mappings, checkpoints, and patient-specific outputs are not distributed.

## Inventory

The file-level inventory is maintained in `PUBLIC_RELEASE_MANIFEST.csv`. It records the path, Git blob object ID, and byte size for each file in the repository tree. Git blob IDs are not SHA-256 checksums of raw file contents.

## Corrections to earlier publication notes

Earlier versions of this report and other documentation contained inaccurate or stale statements, including an incorrect default branch, inconsistent file counts, references to files absent from the published tree, and claims that the LessIO snapshot was runnable. Those statements are superseded by the current repository tree and documentation.

The LessIO directory contains only a README and configuration file. The PDO lesion and PDOV3 directories are partial snapshots and are not represented as complete, independently reproducible packages. The tools directory does not contain `audit_normalization.py`.

## Verification limits

This report is a documentation correction, not a fresh security, privacy, licensing, code-execution, or clinical validation audit. No blanket claim that a fixed number of technical scans passed is made here. Future changes require their own review.

## Rights and citation

No explicit open-source license is granted. See `LICENSE_STATUS.md`. Citation metadata is provided in `CITATION.cff`; no DOI is asserted.
