# Research Map

## Included in this public candidate

```mermaid
flowchart TD
    A[Private source workspace<br/>read-only] --> B[Curated v2 release candidate]
    B --> C[PDO-lesion synthetic pilot<br/>code + tests + configs]
    B --> D[Skiplab utility subset]
    B --> E[Tools subset]
    B --> F[PDOV3 documentary subset]
    B --> G[LessIO archived exploratory docs/config]
    B --> H[Release governance docs<br/>manifest/ledger/audit]
```

## Evidence flow (PDO-lesion)

```mermaid
flowchart LR
    S[Synthetic data generator] --> M[PDO-lesion models/ops]
    M --> T[Pytest suite]
    T --> R[Recorded pass result]
    M --> L[Limitations: no clinical validation]
```

## Reading paths

- **Engineer:** `README.md` -> `REPRODUCIBILITY.md` -> `research/src/pdo_lesion/` -> `research/tests/pdo_lesion/`.
- **Research reviewer:** `RESEARCH_STATUS.md` -> `METHODOLOGY.md` -> `reports/RESEARCH_LINE_PDO_LESION.md` -> `SCIENTIFIC_LIMITATIONS.md`.
- **Compliance reviewer:** `DATASET_POLICY.md` -> `REDISTRIBUTION_STATUS.md` -> `RELEASE_AUDIT_REPORT.md` -> `MANIFEST.csv`.

## Not included (by design)

WSG/X1/SPRH/Hyper-Head/Microlocal run artifacts, BrainMetShare-derived materials, checkpoints, and unresolved-permission aggregates are intentionally excluded.
