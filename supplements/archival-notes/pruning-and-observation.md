# Pruning boundaries and a two-lineage observation law

KJye Wang. Archival note accompanying P05 and P07. The definition of longitudinal entropy is due to Noble and Verity. This note gives the deletion and suppression arguments from E07-1, including the positive-mean-depth hypothesis and the obstruction when all mass reaches the root. [Noble and Verity, eq. (0.3)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10705254/) · [P07, Version 0.1](https://doi.org/10.5281/zenodo.24727272)

## Continuity under pruning and suppression

Let a finite rooted tree have fixed positive edge lengths $\ell_e$. Put nonnegative own masses $p_v$ on its vertices, with $\sum_v p_v=1$. Write $d_v$ for the distance from the root to $v$ and $s_e$ for the total mass below edge $e$, including its child endpoint. At height $x$ consider the edges crossing the horizontal section and let $S(x)$ be the sum of their masses. The choice of convention at section endpoints does not affect the integrals. When $S(x)>0$ let $P(x)$ be the vector of crossing masses divided by $S(x)$. The mean depth is

$$
B=\int S(x)\,dx=\sum_e \ell_e s_e=\sum_v p_v d_v .
$$

For $B>0$ the longitudinal entropy $H_L=\log({}^{1}D_L)$ is the mean of the Shannon entropies of the sections weighted by their masses. Use natural logarithms, define $0\log 0=0$, and assign a zero contribution to an empty section.

**Proposition.** Suppose $p(t)\to p^0$ and $B(p^0)>0$. The longitudinal entropy tends to that of the tree obtained by deleting every zero-mass subtree at $p^0$. At the boundary one may also suppress any nonroot unary vertex of zero own mass by joining its two incident edges and adding their lengths. The resulting entropy is the same.

**Proof.** Expanding the entropy at each height gives

$$
H_L
=\frac{\int S(x) H(P(x))\,dx}{B}
=\frac{\int S(x)\log S(x)\,dx-\sum_e\ell_e s_e\log s_e}{B}.
$$

Indeed a fixed edge enters the second term for an interval of length $\ell_e$. All section endpoints belong to a fixed finite set of depths. On each intervening interval $S(x)$ is a finite sum of subtree masses, each linear in $p$. Continuity of $z\log z$ on $[0,1]$ makes the numerator continuous. The denominator tends to the positive $B(p^0)$. Deleting zero-mass edges changes neither expression. At a suppressed unary vertex its zero own mass makes the masses of the incoming and outgoing edges equal. Replacing them by one edge of the combined length preserves the multiset of positive crossing masses at almost every height. It also preserves $B$, so the quotient agrees. Iteration proves the claim. $\square$

When only contemporaneous leaves carry mass and their common depth is $T>0$, $S(x)=1$ almost everywhere on $(0,T)$. The formula reduces to $-\sum_e \ell_e s_e\log(s_e)/T$, the phylogenetic entropy of Allen, Kon and Bar-Yam divided by the common depth. Evenly weighted two- and three-leaf stars therefore give $\log 2$ and $\log 3$. [Allen, Kon and Bar-Yam](https://doi.org/10.1086/600101)

## Root boundary and the normalized balance jump

**Root boundary.** Consider two unit edges from the root to leaves, with total leaf mass $\varepsilon>0$ and root mass $1-\varepsilon$. For leaf shares $q,1-q$ within the nonroot mass, $S(x)=\varepsilon$ on $(0,1)$, so $B=\varepsilon$ and $H_L=H(q,1-q)$. As $\varepsilon\downarrow0$, taking $q=1/2$ or $q=1/4$ gives different limits at the same root-only tree. Thus even on a fixed tree the entropy has no continuous extension to that point.

**Attainment with a single surviving leaf.** For the Noble–Verity normalized Shannon balance $J_N^{(1)}$, section evenness is $H(P)/\log k$ when $k\ge2$ positive child branches cross the section and equals one when $k=1$. On a two-leaf unit star with masses $(1-\varepsilon,\varepsilon)$ and zero root mass the pre-deletion score is $H(1-\varepsilon,\varepsilon)/\log2$, which tends to zero. The surviving unit edge has score one. The signed jump (post-deletion value minus limiting pre-deletion value) therefore attains one. On a three-leaf equal-length star with masses $((1-\varepsilon)/2,(1-\varepsilon)/2,\varepsilon)$, any score that agrees there and on the surviving two-leaf star with the prescribed normalized entropy has jump $1-\log2/\log3$. Thus that star normalization precludes continuity under deletion even before any choice of how to average across different internal nodes. Keeping the original branch count in each originally branching section instead defines a continuous value on that specified skeleton for $B_0>0$, by continuity of the entropy on each section with its denominator fixed and the same vanishing-weight argument as in the pruning formula. P07 gives the separate sharp two-survivor suprema and infima for the normalized score with length-preserving suppression. [P07 pruning theorem and proof](https://github.com/WKJye/tree-balance-pruning-robustness/blob/e7c3e678d48a79a07fa23015eda3436f6362ab4a/manuscript/sections/lengths.tex#L9)

## Neutral two-lineage mean with immigration

Consider positive shares $x$ and $1-x$ on two sister lineages. Their branching balance is $b(x)=4x(1-x)$, also zero at monomorphism. The original two-lineage example in E06-07/共存与谱系更替.md (lines 5–35) identifies the effect of a neutral immigration mechanism on the mean of this observable. In drift time units, let $X$ have the two-allele Wright–Fisher generator

$$
L f(x)=\tfrac12 x(1-x) f''(x)+\tfrac{\eta}{2}(1-2x) f'(x),
$$

with symmetric immigration $\eta\ge 0$ and no selective advantage. Use the usual neutral diffusion on $[0,1]$, absorbing at the two boundaries when $\eta=0$. Substitution gives $L b=2\eta-(1+2\eta)b$. Applying the generator identity to the bounded polynomial $b$ gives a closed linear differential equation for its mean, hence

$$
\mathbb E_x[b(X_t)]
=\frac{2\eta}{1+2\eta}
 +\left(4x(1-x)-\frac{2\eta}{1+2\eta}\right)e^{-(1+2\eta)t}.
$$

When $\eta=0$ this recovers the closed-population decay $4x(1-x)e^{-t}$. For $\eta>1$ and an interior starting point, both shares stay positive. The stationary joint law is $(B_\star,F,C)=(b,1,b)$ with $b\sim\operatorname{Beta}(\eta,1/2)$; this follows by setting the restoring selection coefficient to zero in the stationary density $b^{\eta-1}(1-b)^{-1/2}\exp(\gamma b/2)$ and normalizing. P05 gives the transformed generator and the general stationary density, including the dependence on the selection coefficient $\gamma$. The finite eight-individual experiment in the P06 supplement uses its own no-immigration transition rules. [P05 generator and stationary law](https://github.com/WKJye/clone-tree-evolution-limits/blob/7c190152c5d5c29af2567e82ceff0ef0abc7559a/manuscript/sections/end.tex#L10) · [P06 finite mechanisms](https://github.com/WKJye/clone-tree-observation-laws/blob/9c7eac59de52f9298bb448b1898c2f5d3d7d3e47/supplements/e06-07-information/supplement.tex#L79)

## Source and verification

The pruning source is E07-1/README.md, lines 40–56 and 148–161, at research commit d351da7e89af23a164b573d0624170869d1a4b00. The original program computes longitudinal entropy by positive-mass depth sections and checks equality under deletion and suppression on a finite random-tree benchmark. The proposition above supplies the general written proof. Independent specialist review has not been recorded. [Archived implementation](https://github.com/WKJye/tree-balance-pruning-robustness/blob/e7c3e678d48a79a07fa23015eda3436f6362ab4a/computation/E07-1/verify.py#L196) · [Numerical checks](https://github.com/WKJye/tree-balance-pruning-robustness/blob/e7c3e678d48a79a07fa23015eda3436f6362ab4a/computation/E07-1/verify.py#L256)
