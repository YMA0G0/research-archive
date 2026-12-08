# PDOV3 — Documentary Architecture Map

## Status warning

PDOV3 is included in this archive as a **documentary subset**. This page organizes the concepts described in its README and authoritative specification; the diagram is a conceptual reading aid, not proof that a runnable validated pipeline is present in this repository.

## 1. Conceptual reconstruction stages

```mermaid
flowchart TB
    I["Synthetic or preprocessed feature input"] --> F["Frequency-profile analysis"]
    F --> G["Gain modulation"]
    G --> A["Symbol aggregation"]
    A --> D{"Further intervention / refit?"}
    D -->|Yes| R["Parameter matching / refinement"]
    R --> F
    D -->|No| O["Symbol estimate + provenance record"]
    O --> M["Metrics / visualization outputs (described)"]
```

## 2. Mathematical vocabulary

The documentary specification discusses:

- frequency profiles that represent spectral structure;
- spatial gain fields that modulate frequency components;
- aggregation into discrete symbol estimates;
- iterative intervention/refit and provenance records.

These terms summarize the design vocabulary. The public documentary subset does not provide sufficient executable evidence here to specify a single canonical tensor-level equation for every stage without inventing details. For that reason, this page intentionally avoids filling in undocumented operators or parameterizations.

## 3. Relationship to the PDO-lesion synthetic package

| Dimension | PDO-lesion package | PDOV3 |
|---|---|---|
| Public status | Executable synthetic package | Documentary only |
| Mathematical detail | Code-level discrete operator equations documented | Multi-stage algorithmic concepts documented |
| Tests in this release | Synthetic pytest suite | No runnable validated reconstruction claim |
| Evidence boundary | Software-tested synthetic behavior | Historical/specification record |

The two lines share PDO-related motivation but are not interchangeable implementations, and the archive does not claim a code dependency between them.

## 4. Reading references

- [PDOV3 README](../research/PDOV3/README.md)
- [Authoritative specification](../research/PDOV3/docs/AUTHORITATIVE_SPEC.md)
- [Decision record](../research/PDOV3/docs/DECISIONS.md)
- [Research status](../RESEARCH_STATUS.md)
