# Finite optimization examples and random-tree consequences

KJye Wang. These worked examples and consequences accompany [P02](https://doi.org/10.5281/zenodo.24726789) and [P03](https://doi.org/10.5281/zenodo.24727362). Source locators below refer to research revision **d351da7e89af23a164b573d0624170869d1a4b00**. The computations use the publicly archived programs. Parent vectors use one-based labels, with zero denoting the root.

## Five nodes with a heavy internal label

Two internal labels have own weights 100 and 7. Three leaves have weights 1, 2 and 5. There are six admissible trees. Both forks are binary, so choosing the root and the shallow leaf fixes the tree. The table gives $J^1$ rounded to six decimal places.

| Root mass | Shallow leaf 1 | Shallow leaf 2 | Shallow leaf 5 |
| --- | ---: | ---: | ---: |
| 100 | 0.515556 | 0.590370 | 0.918296 |
| 7 | 0.123763 | 0.160249 | 0.287960 |

For a direct calculation let $r$ be the nonroot internal mass and let $a$ be the shallow leaf, with $b,c$ the other leaves. Set $t=r+b+c$ and $h(x)=x\ln x$. The ratio is

$$
 \frac{h(a+t)-h(a)-h(t)+h(b+c)-h(b)-h(c)}
      {(a+t+b+c)\ln2}.
$$

Enumerating these six placements reproduces the table. The exact binary solver returns one minimizer with parents $(2,0,2,1,1)$ and one maximizer with parents $(0,1,2,2,1)$ for weights in the order $(100,7,1,2,5)$. Their weighted depth sums are 115 and 18 respectively. This is a fixed-$W$ certificate for the example in E02/优势祖先克隆.md, lines 58–67. P02 §3 gives the eventual dominant-ancestor result. [Score evaluator](https://github.com/WKJye/tree-balance-optimization/blob/d22011eedb3e0245d9ddc0c4d4e8fec31e04b68b/computation/E02/verify_solvers.py) · [Exact solver](https://github.com/WKJye/tree-balance-optimization/blob/d22011eedb3e0245d9ddc0c4d4e8fec31e04b68b/computation/E02/optimize.py)

~~~sh
python3 computation/E02/optimize.py 100 7 1 2 5 --internal 1,2 --leaves 3,4,5 --degrees 2 --exact-base 2
~~~

## Constrained extrema and two four-way forks

Three worked instances occur in E02/精确算法与谱系细化.md, lines 132–148. The first allows degrees two and three, fixes node 1 as root, and requires node 2 to be a strict ancestor of node 5. For own weights $(1,1,2,3,4)$, the 32-bit interval solver certifies both labelled witnesses as strictly unique.

| Endpoint | Parents | Rational enclosure |
| --- | --- | --- |
| Minimum | $(0,1,1,2,2)$ | $[9473005301/11408506880,\ 37892021221/45634027520]$ |
| Maximum | $(0,1,2,1,2)$ | $[76894324179/85899345920,\ 76894324211/85899345920]$ |

The second instance uses own weights $(0,2,2,3,4)$, internal nodes 1 and 2, and binary forks. The exact solver uses $J^1=\log_2 R/B$, with weighted depth sum $B$.

| Endpoint | Parents | $R$ | $B$ | Number attaining |
| --- | --- | ---: | ---: | ---: |
| Minimum | $(0,1,1,2,2)$ | $234966429149994773/10711401679872$ | 18 | 1 |
| Maximum | $(2,0,1,1,2)$ | $14348907/1024$ | 14 | 1 |

The third instance fixes the nine-node parent vector $(0,1,1,1,1,2,2,2,2)$ and own weights $(3,2,3,1,4,1,1,2,7)$. Resolve the two four-way forks by adding zero-mass binary vertices. The root receives child masses $(13,3,1,4)$, while node 2 receives $(1,1,2,7)$. Every binary resolution has the same numerator, with $h_2(x)=x\log_2 x$,

$$
 h_2(11)+h_2(21)-h_2(2)-h_2(7)-h_2(13)-h_2(3)-h_2(4).
$$

The best resolution has weighted depth 50 and the worst has depth 88. At each fork, repeatedly combining the two smallest masses minimizes local depth and combining the two largest maximizes it. The local sums are respectively $33+17=50$ and $58+30=88$ if computed directly from the two merge sequences after including their root contributions. [Binary-refinement algorithm](https://github.com/WKJye/tree-balance-optimization/blob/d22011eedb3e0245d9ddc0c4d4e8fec31e04b68b/computation/E02/refine.py)

Run these commands from the P02 repository.

~~~sh
python3 computation/E02/optimize.py 1 1 2 3 4 --root 1 --degrees 2,3 --ancestor 2:5
python3 computation/E02/optimize.py 0 2 2 3 4 --internal 1,2 --degrees 2 --exact-base 2
python3 computation/E02/refine.py 3 2 3 1 4 1 1 2 7 --parents 0,1,1,1,1,2,2,2,2
~~~

## Four and six leaves in the finite PDA and Yule laws

For an equally weighted full binary tree, let $S$ denote the leaf depth sum. Then $J^1=n\log_2(n)/S$. On six leaves there are five atoms. PDA counts are out of 42 plane trees and Yule counts are out of 120 insertion orders. These yield the same shape probabilities as the usual corresponding labelled models.

| $S$ | $J^1/\log_2 6$ | PDA probability | Yule probability |
| ---: | ---: | ---: | ---: |
| 20 | $3/10$ | $8/21$ | $2/15$ |
| 19 | $6/19$ | $2/21$ | $1/15$ |
| 18 | $1/3$ | $4/21$ | $1/5$ |
| 17 | $6/17$ | $4/21$ | $4/15$ |
| 16 | $3/8$ | $1/7$ | $1/3$ |

The left medians are $\log_2(6)/3$ for PDA and $6\log_2(6)/17$ for Yule. On four leaves the two scores, in increasing order, are $8/9$ and $1$. Their probabilities are $(4/5,1/5)$ under PDA and $(2/3,1/3)$ under Yule. All entries and medians were regenerated from the P03 integer recurrences. The source is E05/有限树的精确分布.md, lines 44–56. [Exact distribution program](https://github.com/WKJye/random-tree-balance-limits/blob/6e1813661b0975e46d9e99de1f2785442e1f3edc/computation/finite_law.py) · [Independent enumeration report](https://github.com/WKJye/random-tree-balance-limits/blob/6e1813661b0975e46d9e99de1f2785442e1f3edc/verification/computational_report.md)

Run the following in the P03 repository, using 4 and 6 for the leaf count and each model name in turn.

~~~sh
python3 computation/finite_law.py 6 --model pda --full --quantile 1/2
python3 computation/finite_law.py 6 --model yule --full --quantile 1/2
~~~

## The signed Yule remainder at quadratic truncation

For the equal-weight Yule model let $L=\ln n$, $c=\ln 2$, $a_n=2(H_n-1)$ and $X_n=S/n-a_n$, where $H_n$ is the harmonic sum. P03 §4 gives the signed remainder for every fixed truncation order $k$. In particular the difference between $\mathbb E J^1$ and its quadratic approximation

$$
 \frac{L}{c}\left(\frac1{a_n}-\frac{\mathbb EX_n}{a_n^2}+
                         \frac{\mathbb EX_n^2}{a_n^3}\right)
$$

is $-(16\zeta(3)-19)/(16cL^3)+o(L^{-3})$. To see the sign, the exact remainder for the reciprocal is $-X_n^3/[a_n^3(a_n+X_n)]$. The normalized limit appearing in the mean expansion is $-\mathbb E Q^3/(16c)$, and the centered QuickSort limit satisfies $\mathbb E Q^3=16\zeta(3)-19>0$. This sign refers to the true mean minus the approximation as $n$ tends to infinity. The source is E05/Yule树的二阶分布.md, lines 57–73. [P03 expansion](https://github.com/WKJye/random-tree-balance-limits/blob/6e1813661b0975e46d9e99de1f2785442e1f3edc/manuscript/sections/yule.tex#L75) · [Hennequin, p. 331](https://www.numdam.org/article/ITA_1989__23_3_317_0.pdf#page=15)
