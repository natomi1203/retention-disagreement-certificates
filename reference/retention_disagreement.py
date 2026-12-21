#!/usr/bin/env python3
"""Dependency-free reference calculations for retention-disagreement certificates."""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Certificate:
    """One-sided disagreement certificate and fail-closed label decision."""

    disagreeing_clusters: int
    total_clusters: int
    alpha: float
    confidence_level: float
    upper_disagreement_probability: float
    bounded_metric_effect_upper: float
    minimum_effect: float
    stop_before_labels: bool
    labels_may_open: bool


def _validate_count_inputs(disagreeing_clusters: int, total_clusters: int, alpha: float) -> None:
    if isinstance(disagreeing_clusters, bool) or not isinstance(disagreeing_clusters, int):
        raise TypeError("disagreeing_clusters must be an integer")
    if isinstance(total_clusters, bool) or not isinstance(total_clusters, int):
        raise TypeError("total_clusters must be an integer")
    if total_clusters <= 0:
        raise ValueError("total_clusters must be positive")
    if not 0 <= disagreeing_clusters <= total_clusters:
        raise ValueError("disagreeing_clusters must be between zero and total_clusters")
    if not math.isfinite(alpha) or not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be finite and strictly between zero and one")


def _binomial_cdf(disagreeing_clusters: int, total_clusters: int, probability: float) -> float:
    """Return P[X <= disagreeing_clusters] for X ~ Binomial(total_clusters, probability)."""

    if probability <= 0.0:
        return 1.0
    if probability >= 1.0:
        return 1.0 if disagreeing_clusters == total_clusters else 0.0

    log_probability = math.log(probability)
    log_complement = math.log1p(-probability)
    terms = []
    for count in range(disagreeing_clusters + 1):
        terms.append(
            math.lgamma(total_clusters + 1)
            - math.lgamma(count + 1)
            - math.lgamma(total_clusters - count + 1)
            + count * log_probability
            + (total_clusters - count) * log_complement
        )
    largest = max(terms)
    return math.exp(largest) * math.fsum(math.exp(term - largest) for term in terms)


def clopper_pearson_upper(
    disagreeing_clusters: int,
    total_clusters: int,
    alpha: float = 0.05,
) -> float:
    """Return the exact one-sided Clopper--Pearson upper confidence limit.

    The binomial model requires IID or exchangeable Bernoulli cluster indicators
    with a common disagreement probability. For a fixed enumerated cohort, the
    observed disagreement fraction is descriptive rather than a superpopulation
    confidence statement.
    """

    _validate_count_inputs(disagreeing_clusters, total_clusters, alpha)
    if disagreeing_clusters == total_clusters:
        return 1.0
    if disagreeing_clusters == 0:
        return 1.0 - alpha ** (1.0 / total_clusters)

    lower = 0.0
    upper = 1.0
    for _ in range(200):
        midpoint = (lower + upper) / 2.0
        if _binomial_cdf(disagreeing_clusters, total_clusters, midpoint) > alpha:
            lower = midpoint
        else:
            upper = midpoint
    return upper


def build_certificate(
    disagreeing_clusters: int,
    total_clusters: int,
    minimum_effect: float,
    alpha: float = 0.05,
) -> Certificate:
    """Build a fail-closed certificate without behavioral labels."""

    if not math.isfinite(minimum_effect) or not 0.0 <= minimum_effect <= 1.0:
        raise ValueError("minimum_effect must be finite and between zero and one")
    upper = clopper_pearson_upper(disagreeing_clusters, total_clusters, alpha)
    stop = upper < minimum_effect
    return Certificate(
        disagreeing_clusters=disagreeing_clusters,
        total_clusters=total_clusters,
        alpha=alpha,
        confidence_level=1.0 - alpha,
        upper_disagreement_probability=upper,
        bounded_metric_effect_upper=upper,
        minimum_effect=minimum_effect,
        stop_before_labels=stop,
        labels_may_open=not stop,
    )


def cluster_disagrees(
    candidate_sets_a: Sequence[Iterable[Any]],
    candidate_sets_b: Sequence[Iterable[Any]],
) -> bool:
    """Return whether any aligned query candidate set differs within a cluster."""

    if len(candidate_sets_a) != len(candidate_sets_b):
        raise ValueError("aligned clusters must contain the same number of queries")
    return any(
        frozenset(candidates_a) != frozenset(candidates_b)
        for candidates_a, candidates_b in zip(candidate_sets_a, candidate_sets_b)
    )


def recall(candidates: Iterable[Any], targets: Iterable[Any]) -> float:
    """Return set Recall; targets must be nonempty."""

    candidate_set = frozenset(candidates)
    target_set = frozenset(targets)
    if not target_set:
        raise ValueError("targets must be nonempty")
    return len(candidate_set & target_set) / len(target_set)


def recall_difference_bound(
    candidates_a: Iterable[Any],
    candidates_b: Iterable[Any],
    targets: Iterable[Any],
) -> tuple[float, float]:
    """Return the absolute Recall difference and its symmetric-difference bound."""

    candidate_set_a = frozenset(candidates_a)
    candidate_set_b = frozenset(candidates_b)
    target_set = frozenset(targets)
    if not target_set:
        raise ValueError("targets must be nonempty")
    difference = abs(recall(candidate_set_a, target_set) - recall(candidate_set_b, target_set))
    bound = min(1.0, len(candidate_set_a ^ candidate_set_b) / len(target_set))
    return difference, bound


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disagreeing", type=int, required=True, help="disagreeing cluster count")
    parser.add_argument("--total", type=int, required=True, help="total cluster count")
    parser.add_argument("--minimum-effect", type=float, required=True, help="frozen effect threshold")
    parser.add_argument("--alpha", type=float, default=0.05, help="one-sided error rate")
    arguments = parser.parse_args()
    result = build_certificate(
        arguments.disagreeing,
        arguments.total,
        arguments.minimum_effect,
        arguments.alpha,
    )
    print(json.dumps(asdict(result), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
