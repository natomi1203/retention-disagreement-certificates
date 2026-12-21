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
  frozen grid, so the bounded candidate-metric contrast is exactly zero within
  both evaluated fixed cohorts. Under the stated exchangeable superpopulation
  sensitivity model, the 95% caps are 0.153% and 0.111%.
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
- `reference/retention_disagreement.py`: dependency-free certificate and Recall-bound implementation.
- `tests/`: exact-reference, exhaustive finite-model, and corrupted-release tests.
- `MANIFEST.sha256`: SHA-256 binding for every public artifact except the manifest and its root record.
- `PUBLICATION_BOUNDARY.md`: fixed-cohort, provenance, privacy, and accessibility claim boundaries.
- `scripts/verify_release.py`: fail-closed verification of the manifest, schemas, release boundary, and reported values.

Raw events, row-level candidates, user or item identifiers, histories,
checkpoints, internal storage locations, credentials, and client data are not
included. Public datasets remain subject to their original distribution terms.

## Verify

```bash
python3 scripts/verify_release.py
python3 -O scripts/verify_release.py
python3 -m unittest discover -s tests -v
```

Expected output:

```text
retention-disagreement public release: PASS
```

Both verifier commands must print the same PASS line. The verifier uses
explicit exceptions rather than `assert`, checks the complete artifact
manifest and JSON identities, recomputes the certificate and central reported
values, and rejects common private-path and credential markers. The test suite
also confirms that an empty evidence artifact, a corrupted estimate, or a
missing protocol fails under normal and optimized Python.

## Build and validate the tagged paper

The paper requires the current LaTeX tagged-PDF implementation and is built
with the pinned TeX Live 2026 container below. Tectonic's bundled LaTeX 2021 is
too old for `\DocumentMetadata` and must not be used for the release PDF.

```bash
docker run --platform linux/amd64 --rm -v "$PWD:/work" -w /work/paper \
  ghcr.io/xu-cheng/texlive-alpine-small@sha256:37f96f5d6fb86a80adbf1bbc31276801beec02513a0307458ecf27ab1bb87b17 \
  sh -lc 'export PATH=/opt/texlive/texdir/bin/x86_64-linuxmusl:$PATH; \
    lualatex -interaction=nonstopmode -halt-on-error paper.tex; \
    bibtex paper; \
    lualatex -interaction=nonstopmode -halt-on-error paper.tex; \
    lualatex -interaction=nonstopmode -halt-on-error paper.tex'

docker run --platform linux/amd64 --rm -v "$PWD/paper:/data:ro" \
  verapdf/cli@sha256:63368707c56282f201d51c04b6697e0f25ba80fae48a855955cecb31512f2d88 \
  -f ua2 /data/paper.pdf
```

The expected veraPDF result is `isCompliant="true"` with zero failed rules and
zero failed checks under the PDF/UA-2 plus Tagged PDF validation profile.

To reproduce a certificate directly:

```bash
python3 reference/retention_disagreement.py \
  --disagreeing 0 --total 1959 --minimum-effect 0.005
```

The empirical evaluations use fixed cohorts selected by deterministic rules,
not probability samples. Their observed disagreement bounds are exact within
those cohorts. The Clopper--Pearson values are model-based superpopulation
sensitivity analyses that require IID or exchangeable common-probability
cluster indicators from a defined inferential population.

## Provenance

This release was curated from private research revision
`f2b9f3030acb9c9d68bf67da5138e464bf5ffa72`.

The PDF SHA-256 is:

```text
68b5544703646db88f4984a3610291c7fb6c5490dfe222961388391a3b308caf
```

## Citation

```bibtex
@article{tomita2026before,
  title={Before Opening Labels: Finite-Sample Retention-Disagreement Certificates for Tree Retrieval},
  author={Tomita, Naoyuki},
  year={2026},
  note={Preprint, version 1.2.0},
  url={https://github.com/natomi1203/retention-disagreement-certificates}
}
```

## AI disclosure

General-purpose AI tools assisted implementation, adversarial review, and
editing. The author fixed the evidence boundaries and accepts responsibility
for the release. Private execution and protocol chronology are not treated as
independently verified by the public package; see `PUBLICATION_BOUNDARY.md`.

## Rights

Copyright © 2026 Naoyuki Tomita. All rights reserved.
