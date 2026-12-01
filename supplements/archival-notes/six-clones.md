# An extremal witness with mass-bearing ancestors

In the finite E02 example, six labelled clones have exclusive masses (9, 6, 1, 2, 4, 5). Clone 1 is the root, clone 2 is internal, and clones 3–6 are leaves. Clone 2 must be an ancestor of clone 6, and each internal outdegree is either two or three. The E02 exact interval solver certifies unique labelled extremizers. Its 40-bit rational enclosures are contained in the decimal intervals shown below.

| Endpoint | Children of clone 2 | Children of the root | Outward interval for the optimum |
| --- | --- | --- | --- |
| Minimum | 4, 5, 6 | 2, 3 | [0.5498916658, 0.5498916659] |
| Maximum | 3, 4, 6 | 2, 5 | [0.7812026189, 0.7812026190] |

The root's own mass does not contribute to any parent's strict descendant mass, or to the proportions of its own children. Changing its mass from 9 to 900 leaves the score of every feasible arrangement unchanged. Running the published solver with both inputs returned identical endpoint certificates. The source is the six-clone example in `E02/README.md`, source commit `d351da7e89af23a164b573d0624170869d1a4b00`. The published general optimization theorem is in P02 §3. [Fixed P02 solver](https://github.com/WKJye/tree-balance-optimization/blob/d22011eedb3e0245d9ddc0c4d4e8fec31e04b68b/computation/E02/optimize.py) · [First certificate](certificates/six-clones-root-9.json) · [Root-mass check](certificates/six-clones-root-900.json)

From the fixed P02 repository run the following with 9 and then 900 as the first mass.

```sh
python3 -B computation/E02/optimize.py 9 6 1 2 4 5 --root 1 --internal 1,2 --leaves 3,4,5,6 --degrees 2,3 --ancestor 2:6 --bits 40
```
