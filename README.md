# Before Opening Labels: Finite-Sample Retention-Disagreement Certificates for Tree Retrieval

This repository is the public release of the third PTD paper:

> **Before Opening Labels: Finite-Sample Retention-Disagreement Certificates for Tree Retrieval**  
> Naoyuki Tomita — Independent Researcher, Tokyo, Japan

[**View the paper (PDF)**](paper/paper.pdf) · [**Read the TeX source**](paper/paper.tex)

**Keywords:** recommender systems · information retrieval · candidate generation · tree retrieval · finite beam search · offline evaluation · reproducibility

## What the paper establishes

The paper formalizes a necessary condition for comparing aggregation rules in
finite-beam tree retrieval: if two rules return the same candidate sets, no
candidate-set metric can distinguish them. A one-sided exact binomial upper
limit turns observed candidate disagreement into a fail-closed label-admission
certificate.

The empirical studies preserve null and negative findings:

- **Online Retail II:** no candidate disagreement was observed across the
  registered grid. At 95% confidence, the effect caps were 0.153% in validation
  and 0.111% in locked test, below the frozen 0.5% threshold.
- **Amazon Musical Instruments:** a 100% target-blind disagreement screen made
  the comparison informative, but true-sum reduced locked Recall@600 by 3.27
  percentage points relative to max (95% CI [−3.55, −2.99]).
- **Taobao UserBehavior:** under the learned tree at beam 200, true-sum improved
  first-prune target survival by 0.358 points (95% CI [0.240, 0.476]) while its
  Recall@200 contrast was −0.0048 points (95% CI [−0.0233, 0.0134]).

The certificate is therefore an **informativeness gate**, not a guarantee of
effect direction, final quality, or causal mechanism.

## Contents

- `paper/`: four-page two-column preprint, TeX source, bibliography, and citation audit.
- `protocols/`: frozen study contracts, amendments, estimands, and theorem note.
- `evidence/`: aggregate-only reports used by the manuscript.
- `scripts/verify_release.py`: verifies the release boundary and key reported values.

Raw events, row-level candidates, user or item identifiers, histories,
checkpoints, internal storage locations, credentials, and client data are not
included. Public datasets remain subject to their original distribution terms.

## Verify

```bash
python3 scripts/verify_release.py
```

Expected output:

```text
retention-disagreement public release: PASS
```

The verifier checks the PDF digest, parses every aggregate JSON artifact,
recomputes the central reported values, and rejects common private-path and
credential markers.

## Provenance

This release was curated from private research revision
`f2b9f3030acb9c9d68bf67da5138e464bf5ffa72`.

The PDF SHA-256 is:

```text
a0884fc1c0f181d37438eaec9fc3028849294f4f718637c2a6984fbf7fe5ac86
```

## Citation

```bibtex
@article{tomita2026before,
  title={Before Opening Labels: Finite-Sample Retention-Disagreement Certificates for Tree Retrieval},
  author={Tomita, Naoyuki},
  year={2026},
  note={Preprint, version 1.0.0},
  url={https://github.com/natomi1203/retention-disagreement-certificates}
}
```

## AI disclosure

General-purpose AI tools assisted implementation, adversarial review, and
editing. The author fixed the evidence boundaries, executed and checked the
analyses, verified the cited claims, and accepts responsibility for the release.

## Rights

Copyright © 2026 Naoyuki Tomita. All rights reserved.
