# Retention disagreement as a necessary condition

Let a query (q) have target set (Y_q\neq\varnothing), and let two retrieval
rules return candidate sets (C_A(q)) and (C_B(q)). Define

\[
D(q)=\mathbf{1}\{C_A(q)\neq C_B(q)\}.
\]

## Proposition 1: bounded set-metric contrast

For any metric (M(C,Y)\in[0,1]) that depends on a retrieval rule only through
its returned candidate set,

\[
\left|\mathbb{E}[M(C_A(q),Y_q)-M(C_B(q),Y_q)]\right|
\leq \Pr(D(q)=1).
\]

### Proof

When (D(q)=0), both rules return the same set and their metric difference is
zero. When (D(q)=1), the absolute difference between two values in [0,1] is
at most one. Therefore the pointwise absolute contrast is at most (D(q)).
The triangle inequality and expectation give the result. ∎

## Proposition 2: query-level Recall bound

For set Recall (R(C,Y)=|C\cap Y|/|Y|),

\[
|R(C_A,Y)-R(C_B,Y)|
\leq
\min\left(1,\frac{|C_A\triangle C_B|}{|Y|}\right).
\]

### Proof

Only targets in the symmetric difference can contribute to one intersection
count but not the other. Hence the absolute difference in intersection counts
is at most 
\(|C_A\triangle C_B|\). Dividing by the nonzero label count and applying the
trivial upper bound of one proves the claim. ∎

## Consequence for finite-beam aggregation

Different internal aggregation scores are not sufficient for a retrieval
effect. They must change a retained frontier or final candidate set. An
outcome-free disagreement audit can therefore identify an *inert region* in
which every candidate-set metric is guaranteed to tie, regardless of the
unobserved labels. The converse does not hold: disagreement permits a metric
difference but does not guarantee that the difference is useful or positive.

The propositions are deterministic statements about returned sets. They do
not establish a causal mechanism, production effect, or universal boundary.

## Proposition 3: structural inertness under a wide beam

Consider a tree whose aggregation rules agree on leaf scores. If every
pre-leaf level contains no more nodes than the beam width, then the search
retains every internal node. Its first possible pruning occurs at the leaf
level, where the aggregation rules agree. The returned candidates are
therefore identical for every query and every label assignment.

### Proof

Proceed by depth. At the first level, every node fits in the beam and is
retained. If every node at depth (d) is retained, expanding them reaches
every node at depth (d+1); by assumption, all pre-leaf nodes again fit in the
beam. Thus all internal paths survive. At the leaf level, both rules use the
same leaf scores and deterministic tie breaking, so they retain and return the
same leaves. ∎

For the 4,100-item balanced trees in the Online Retail II study, the largest
pre-leaf levels contain 513 nodes at branching factor 8 and 129 nodes at
branching factor 32. Both registered beams, 600 and 1200, therefore make
internal-node aggregation structurally inert. This should be checked from
catalog and tree geometry before any behavioral evaluation.

## Proposition 4: a finite-sample label-admission certificate

Let user or session clusters be the statistical units. For a superpopulation
confidence statement, assume the cluster disagreement indicators are IID, or
exchangeable under a common Bernoulli disagreement probability. Define
(D_i=1) when any compared candidate set differs on any evaluated query in
cluster (i), and let (p_D=\Pr(D_i=1)). For a cluster-equal metric bounded in
([0,1]), Proposition 1 applies at the cluster level, so the absolute population
contrast is at most (p_D).

For (x) disagreeing clusters among (n), let (U_{CP}(x,n;\alpha)) be the
one-sided Clopper--Pearson upper confidence limit satisfying

\[
\Pr_{p=U_{CP}}\{X\le x\}=\alpha,
\qquad X\sim\operatorname{Binomial}(n,p).
\]

With confidence (1-\alpha), the absolute bounded-metric contrast is at most
(U_{CP}). If a minimum effect of interest (\delta_{\min}) was fixed without
behavioral outcomes and (U_{CP}<\delta_{\min}), then a labeled comparison
cannot resolve an effect large enough to meet that threshold under the stated
sampling assumptions. It may be stopped before label admission.

For (x=0), the exact limit has the closed form

\[
U_{CP}(0,n;\alpha)=1-\alpha^{1/n}.
\]

This certificate adds a population-level uncertainty statement to the
deterministic sample audit. Exact binomial coverage requires IID or
exchangeable cluster indicators with a common disagreement probability and a
disagreement definition frozen before labels. If the evaluated clusters are a
fully enumerated fixed cohort rather than a sample from a defined
superpopulation, the observed disagreement is descriptive and this sampling
coverage statement is not invoked. When the stop condition does not hold,
labels may open; that outcome does not predict effect sign or quality.
