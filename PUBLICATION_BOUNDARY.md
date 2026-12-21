# Publication and verification boundary

This file defines what version 1.2.0 claims can and cannot be verified from the
public package. It is part of the release manifest.

## Fixed-cohort statistical interpretation

The Online Retail II, Amazon Musical Instruments, and Taobao UserBehavior
evaluations use cohorts selected by deterministic eligibility, time-window,
hash, or storage-slice rules. They are not represented as probability samples.

Candidate equality gives an exact bounded-metric contrast of zero within each
evaluated Online Retail II cohort. The reported Clopper--Pearson values are
model-based superpopulation sensitivity analyses. Their exact coverage requires
IID cluster indicators, or an exchangeable common Bernoulli disagreement
probability, from a defined inferential population. The public release does not
assert that this model arose from the empirical cohort-selection mechanism.

Bootstrap intervals and sign-flip quantities are conditional descriptive
resampling summaries for the fixed cohorts, not design-based population
coverage guarantees.

## Protocol chronology and private execution

The public repository does not independently timestamp the private protocol
history or reproduce the protected row-level execution. Protocol creation
dates, state labels, execution ordering, and the private source revision are
provenance assertions carried forward from the research workspace. The paper
does not rely on them as independently verified proof of preregistration.

The public verifier establishes release integrity, aggregate internal
consistency, exact recomputation of the published certificate values, and the
absence of selected private markers. It does not establish that private code
ran at a particular time or that protected rows match the aggregate evidence.

## Privacy boundary

Raw events, identifiers, histories, row-level candidates, model checkpoints,
and label vaults are intentionally not published. This limits independent
empirical reconstruction while preserving the declared aggregate-only release
boundary.

## Accessibility boundary

The distributed paper is generated as tagged PDF 2.0 with PDF/UA-2 metadata, a
document structure tree, language metadata, table header tags, and attached
MathML for formulas. Automated tagging does not replace testing with assistive
technology, so the release claims structural tagging rather than universal
reader compatibility.
