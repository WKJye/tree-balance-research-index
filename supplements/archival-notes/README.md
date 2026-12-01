# Finite mixed-degree and chronological tree laws

[English supplement (PDF)](notes.pdf) · [LaTeX](notes.tex)

Sections 1 and 2–3 transcribe established results from E05 and E06-6 respectively. Section 1 gives the finite root-partition convolution and the four-leaf perfect-score probabilities. Sections 2–3 give perturbation examples, the conditional law of relative chronological branch lengths, and its exact testing power on a prescribed jump sequence. The latter experiment requires access to the specified event history.

The research source is the committed snapshot `d351da7e89af23a164b573d0624170869d1a4b00`. The relevant passages are the mixed-outdegree section of `E05/README.md` and §§4–5 of `E06-6/README.md`. Neither passage carries a claim of priority here. Compare the [P03 finite-law exposition](https://github.com/WKJye/random-tree-balance-limits/tree/6e1813661b0975e46d9e99de1f2785442e1f3edc/manuscript), the [P05 score comparison](https://github.com/WKJye/clone-tree-evolution-limits/tree/7c190152c5d5c29af2567e82ceff0ef0abc7559a/manuscript) and the [P06 observation laws](https://github.com/WKJye/clone-tree-observation-laws/tree/dc9c0bd31d7932158989a1dcf2d95631efc3753a/manuscript).

Run `python3 check_four_leaves.py` here to enumerate the labelled trees. The independent check counted 4 perfect scores among 26 trees of mixed outdegree, and 3 among 15 binary trees. Run `python3 -B computation/E06-6/verify.py` in the fixed P05 checkout. Its recorded rerun checked 600 equal-edge weighted trees, 12 length/weight combinations, 12 selective birth laws, 12 clock-power integrals and 250 pairwise star bounds. The finite examples and the written probability proofs have distinct verification scopes. [Original checker](https://github.com/WKJye/clone-tree-evolution-limits/blob/7c190152c5d5c29af2567e82ceff0ef0abc7559a/computation/E06-6/verify.py)

Build the two-page supplement with `tectonic notes.tex`. The original papers retain their version DOIs. The [E02 six-clone witness and certificates](six-clones.md) record a separate example of the P02 optimizer with mass-bearing ancestors. The license for this supplement is CC BY 4.0 and the enumeration script is MIT. No independent specialist review is recorded.

## Other recovered passages

- [Longitudinal entropy at a pruning boundary](pruning-and-observation.md) treats the positive-mean-depth condition, degree-two suppression and the root boundary. It also records the finite-time neutral two-lineage mean with immigration, a specialization of the P05 score diffusion.
- [Optimization and random-tree examples](optimization-and-random-examples.md) gives the additional E02 extremal witnesses and E05 finite probabilities with links to their original solvers.
