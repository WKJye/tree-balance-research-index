# Tree Balance Research Index

KJye Wang · Eight English preprints, their mathematical dependencies, and their archival supplements. Each paper has a stable, individually citable Version 0.1 DOI.

## Published papers

All three time columns refer to **1 December 2026 UTC**. These events fall on **2 December 2026 in Japan (UTC+09:00)**, the edition date shown by the papers. GitHub reports the time of public release; Zenodo reports record creation; DataCite records DOI registration. The version links lead to the original PDFs and reproducibility packages. The [machine-readable catalogue](catalog/papers.tsv) also gives series DOIs, fixed commits, and timestamps at source precision.

| Paper and GitHub release | Version DOI | GitHub release (UTC) | Zenodo record created (UTC) | DataCite registered (UTC) |
| --- | --- | --- | --- | --- |
| P01 · [Global Broom Minimizers and Phase Transitions of a Weighted Tree Balance Index](https://github.com/WKJye/broom-tree-extrema/releases/tag/v0.1.0) | [10.5281/zenodo.24726107](https://doi.org/10.5281/zenodo.24726107) | 17:38:18 | 17:35:18 | 17:35:19 |
| P02 · [Optimizing a Universal Tree Balance Index under Mass and Topology Constraints](https://github.com/WKJye/tree-balance-optimization/releases/tag/v0.1.0) | [10.5281/zenodo.24726789](https://doi.org/10.5281/zenodo.24726789) | 18:15:45 | 18:21:49 | 18:38:38 |
| P03 · [Random Tree Balance with Heterogeneous Leaf Abundances: Limit Laws and Sharp Inverse-Moment Thresholds](https://github.com/WKJye/random-tree-balance-limits/releases/tag/v0.1.0) | [10.5281/zenodo.24727362](https://doi.org/10.5281/zenodo.24727362) | 18:24:38 | 18:35:03 | 18:35:06 |
| P04 · [Coupling Leaf Abundance to Random Tree Shape: Attainable Laws and Changes of Scale](https://github.com/WKJye/tree-shape-abundance-coupling/releases/tag/v0.1.0) | [10.5281/zenodo.24727236](https://doi.org/10.5281/zenodo.24727236) | 18:14:07 | 18:33:24 | 18:33:25 |
| P05 · [Balance Laws for Growing Clone Trees at a Population Hitting Time](https://github.com/WKJye/clone-tree-evolution-limits/releases/tag/v0.1.0) | [10.5281/zenodo.24727101](https://doi.org/10.5281/zenodo.24727101) | 18:13:48 | 18:33:47 | 18:40:05 |
| P06 · [Identifiability, Information Loss, and Sampling Laws for Stopped Clone Trees](https://github.com/WKJye/clone-tree-observation-laws/releases/tag/v0.1.0) | [10.5281/zenodo.24727195](https://doi.org/10.5281/zenodo.24727195) | 18:14:15 | 18:28:30 | 18:28:32 |
| P07 · [Pruning Limits and Robust Branch Balance on Weighted Rooted Trees](https://github.com/WKJye/tree-balance-pruning-robustness/releases/tag/v0.1.0) | [10.5281/zenodo.24727272](https://doi.org/10.5281/zenodo.24727272) | 18:17:26 | 18:35:40 | 18:35:43 |
| P08 · [Conditional Tests and Error Propagation for Tree Balance under Incomplete Observation](https://github.com/WKJye/tree-balance-inference/releases/tag/v0.1.0) | [10.5281/zenodo.24727240](https://doi.org/10.5281/zenodo.24727240) | 18:17:54 | 18:34:00 | 18:34:01 |

## How the results fit together

| Paper | Mathematical inputs and relationship to the other papers |
| --- | --- |
| P01 | Starts from the weighted entropy balance index of Lemant et al. and the broom question of Manojlović et al. Its all-positive-leaf optimization theorem has zero internal masses. |
| P02 | Shares the balance definition with P01. Internal mass and constraints on topology change the feasible set. P02 supplies constrained reconstruction tools used by P08. |
| P03 | Uses the binary entropy–depth identity, random-tree path lengths and marked-leaf laws. The weighted limit and inverse-moment classification assumes independently assigned deterministic masses. |
| P04 | Extends the random-tree setting of P03 to shape-dependent assignments. PDA/Yule geometry is shared; the admissible couplings, depth tilts and inheritance models require additional hypotheses. |
| P05 | Starts from an explicit growing clone-tree process stopped at a population hitting time. It applies the branch scores defined in the P07 line to neutral and rare-mutation limits. |
| P06 | Uses explicit clone-tree experiments related to P05. Conditioning, recordable event histories and sampling kernels determine its identifiability and power results. The E06-07 supplement also applies P07 score definitions. |
| P07 | Develops deterministic pruning, metric and sampling results for weighted trees and defines robust branch balance. Its structural results underlie the applications in P05, the P06 supplement and P08. |
| P08 | Combines reconstruction and conditional assignments with P07 pruning and score bounds, then propagates these through incomplete observation, sampling and cohort inference. |

## Source and destinations

The common research source is revision `d351da7e89af23a164b573d0624170869d1a4b00`. The original commit supplies provenance; public release times are recorded above. The [inventory](catalog/inventory.md) explains how entries were counted and how to read their evidence. The [family-level reconciliation](catalog/family-review.md) describes overlaps and scope decisions.

- [Written statement and passage destinations](catalog/written.tsv) · [Source document inventory](catalog/documents.tsv) · [All tracked source paths](catalog/source-files.tsv) · [Theorems and sections in the original English editions](catalog/manuscript.tsv)
- [Lean kernel declarations](catalog/formal.tsv) · [Formalization modules and source hashes](catalog/formal-modules.tsv) · [Historical archive member dispositions](catalog/historical.tsv)

## Supplements to the original editions

- [P01 E01 extrema supplement](https://github.com/WKJye/broom-tree-extrema/releases/tag/supplement-e01-v1.0.0) covers maxima, full-score feasibility, equal-mass merge search, and exact or interval extremal computation.
- [P06 E06-07 mechanism supplement](https://github.com/WKJye/clone-tree-observation-laws/releases/tag/supplement-e06-07-v1.0.0) reports conditional information and comparisons among five specified finite mechanisms. It links the P05 evolution and P07 score results.
- [Archival notes for E05 and E06-6](supplements/archival-notes/README.md) recover the mixed-outdegree finite law, four-score perturbations and the conditional clock-power calculation. [PDF](supplements/archival-notes/notes.pdf)

- [P02 six-clone extremal witness](supplements/archival-notes/six-clones.md) includes two machine-readable certificates for the original coexistence example.

- [Further E02/E05 numerical witnesses](supplements/archival-notes/optimization-and-random-examples.md) and [P07 longitudinal entropy and a P05 neutral-diffusion specialization](supplements/archival-notes/pruning-and-observation.md) supply explicit passages from the source register.

The eight paper DOIs identify the original v0.1 deposits. Cite a later supplement by its own release URL or immutable commit alongside its parent paper. The [release evidence](verification/github-releases.tsv) associates each earlier tag with its original deposited commit.

## Verification and citation

On 2 December 2026 JST, independent DataCite queries returned eight findable registered version DOIs and eight successful DOI resolutions. All 32 anonymously downloaded files (5,434,790 bytes) matched the recorded SHA-256 values. Consult the [protocol and dated results](verification/README.md) for exact hashes and checks on source ZIPs and PDFs.

For a mathematical result, cite KJye Wang, the individual paper title, Preprint, Version 0.1 (2026), and the corresponding version DOI. For a supplement use its specific public release. Each preprint records its field-specific prior work, AI assistance and status of specialist review. Original research documents are CC BY 4.0, original source code is MIT, and third-party materials retain their original terms. [Rights](LICENSE)
