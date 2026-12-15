# Registered estimands and claim boundary

The adaptive arm is compared with two fixed arms: max-descendant and
true-sum-mass. Let \(R_{a,c}\) be cluster-equal-weighted purchase Recall@600
for arm \(a\) in preregistered condition \(c\).

## Primary claim

The future dataset-specific contract will define a finite condition set
\(\mathcal{C}\), a non-inferiority margin, bootstrap repetitions, multiplicity
family, and a power gate before any fit or outcome access. The adaptive method
is eligible for a positive claim only if it is non-inferior to the better
fixed arm under the registered aggregate and improves the registered
worst-condition robustness functional:

\[
\min_{c\in\mathcal{C}} R_{\mathrm{adaptive},c}
- \max_{a\in\{\mathrm{max},\mathrm{sum}\}}\min_{c\in\mathcal{C}} R_{a,c}.
\]

The future contract must state whether this functional is tested directly or
reported with simultaneous uncertainty bounds. It may not be selected after
validation outcomes are read.

## Supporting endpoint

First-prune correct-purchase path survival is reported for the same arms and
conditions. It is a mechanism diagnostic. Correlation with Recall does not
identify path survival as a mediator or cause.

## Prohibited conclusions

This study cannot establish universal superiority of information-preserving
aggregation, prove a production effect, or attribute an observed improvement
to a particular gate feature without a separate intervention.

## Completed decision

The Online Retail II execution instantiated the future contract with four
conditions, a 0.005 non-inferiority margin, 10,000 customer-cluster bootstrap
repetitions, and a four-test Holm family. The adaptive arm was exactly tied to
both fixed arms in validation and the locked test. Non-inferiority therefore
held, but the worst-condition robustness contrast was zero with a [0, 0]
bootstrap interval and Holm-adjusted one-sided p=1.0. The conjunction required
for a positive claim was not satisfied.

## Post hoc label-free diagnostic

After the completed decision, the study added a separate label-free mechanism
diagnostic. It treats candidate-set disagreement probability and symmetric
difference as necessary-condition bounds on possible metric contrasts. This
extension does not define a new behavioral estimand, does not reopen Recall or
path-survival inference, and cannot change the completed confirmatory decision.
The subsequent layerwise audit established that both registered beams contain
every pre-leaf level, making internal aggregation structurally unidentifiable
in the completed real-data grid.

## Fresh external locked estimand

The Musical Instruments extension freezes one structurally identifiable
condition, branching factor 32 and beam 600. Validation labels remain sealed;
target-blind validation contexts only determine whether max and true-sum
candidate disagreement exceeds the 2% admission threshold. The locked primary
estimand is customer-equal Recall@600 for true-sum minus max, averaged over
three fixed tree seeds, with a paired 10,000-repetition user-cluster bootstrap
interval. The observed estimate is −0.032713 with 95% interval
[−0.035505, −0.029920]. It is reported separately and is not pooled with prior
PTD datasets.
