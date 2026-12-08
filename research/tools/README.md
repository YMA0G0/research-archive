# Research Tools — Selected Utilities

## Scope and status

This directory contains three standalone Python utilities. It is not a unified CLI package: the scripts have different dependencies, assumptions, and execution contexts. No dependency lockfile or clean-environment test report is included.

## 1. Process utility — procutil.py

This utility inspects Linux /proc command lines and can send signals to matching processes. Its main safety rule is to filter candidates by argv[0] interpreter and exclude shell processes, reducing the chance of matching the command that launched the search itself.

For a candidate process \(p\), the selection condition is effectively

$$
\operatorname{match}(p)=
\operatorname{pid}(p)\ne\operatorname{pid}_{self}
\land
\operatorname{basename}(\operatorname{argv}_0(p))\in I
\land
\operatorname{pattern}\subseteq\operatorname{cmdline}(p),
$$

with shell exclusion enabled by default. The CLI can list matching PIDs or send TERM, INT, or KILL. **Signal delivery is destructive**: inspect the match set carefully before using a signalling option. The helper's Python function has a dry-run parameter, but the exposed CLI does not expose that flag.

## 2. Tversky feasibility script — feasibility_tversky.py

This is a narrowly scoped historical optimization-feasibility experiment. Its own header explicitly says it is not evidence for the research hypothesis. It imports an external project from a hard-coded local path, selects a fixed subset of positive training slices, asserts that test-split patients are absent, and checks finite loss/gradients, gradient direction, and a tiny synthetic overfit.

The objective is a BCE-plus-focal-Tversky control:

$$
TI=\frac{TP+\epsilon}{TP+\alpha FP+\beta FN+\epsilon},
\qquad
\mathcal{L}=\mathcal{L}_{BCE}+(1-TI)^\gamma.
$$

The script uses \(\alpha=0.3\), \(\beta=0.7\), and \(\gamma=0.75\) in the recorded run configuration. These settings document the feasibility check; they are not a validated optimum. The script cannot run from this archive alone because it depends on a separate local project and dataset path.

## 3. Source change gate — source_manifest.py

This utility computes SHA-256 hashes over a declared set of source directories and selected published reports. It deliberately excludes volatile run outputs such as live dashboards, checkpoints, probability maps, bytecode caches, and other run artifacts. The resulting manifest can be recorded, compared, or used to enforce a declared changed-path allowlist.

For each included file \(f\), the recorded digest is

$$
h_f=\operatorname{SHA256}(\operatorname{bytes}(f)).
$$

The verification result classifies paths as added, modified, or removed. With an explicit expected-path set \(E\), the gate fails if

$$
\Delta_{changed}\\setminus E\\ne\\varnothing.
$$

The default manifest path is relative to the parent project root expected by this utility. Because that parent project and its baseline manifest are not part of this public archive, the tool is not a self-contained repository-wide integrity checker here.

## 4. Relationship and data flow

\`\`\`mermaid
flowchart TD
    P[Linux process table /proc] --> PU[procutil.py]
    PU --> LIST[Candidate PID listing]
    PU --> SIG[Optional TERM / INT / KILL]
    EXT[External local research project + authorized data] --> FV[feasibility_tversky.py]
    FV --> FE[Optimization feasibility report]
    SRC[Project source tree] --> SM[source_manifest.py]
    SM --> HASH[SHA-256 source manifest]
    HASH --> GATE[Added / modified / removed gate]
\`\`\`

These are independent utilities. There is no shared runtime or common pipeline between them.

## 5. Safe-use and reproducibility notes

- Review the target process list before sending a signal; a process match is not proof that the process is safe to terminate.
- Do not run feasibility_tversky.py without confirming the external project path, dataset authorization, and train/test separation.
- source_manifest.py hashes only its configured source scope; it does not prove that data, checkpoints, or every repository artifact are unchanged.
- The public archive contains no generated feasibility report or source-manifest baseline for these utilities.
- No performance, scientific, or clinical conclusion follows from the presence of these scripts.
