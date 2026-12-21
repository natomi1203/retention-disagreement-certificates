from __future__ import annotations

import itertools
import math
import unittest

from reference.retention_disagreement import (
    build_certificate,
    clopper_pearson_upper,
    cluster_disagrees,
    recall_difference_bound,
)


class ClopperPearsonTests(unittest.TestCase):
    def test_published_zero_disagreement_limits(self) -> None:
        self.assertEqual(
            clopper_pearson_upper(0, 1959),
            0.0015280463916598208,
        )
        self.assertEqual(
            clopper_pearson_upper(0, 2690),
            0.0011130352365503748,
        )

    def test_small_closed_form_reference(self) -> None:
        self.assertTrue(
            math.isclose(
                clopper_pearson_upper(1, 2),
                math.sqrt(0.95),
                rel_tol=0.0,
                abs_tol=1e-14,
            )
        )

    def test_all_disagreeing_limit_is_one(self) -> None:
        self.assertEqual(clopper_pearson_upper(4096, 4096), 1.0)

    def test_gate_equality_may_open_labels(self) -> None:
        result = build_certificate(1, 2, math.sqrt(0.95))
        self.assertFalse(result.stop_before_labels)
        self.assertTrue(result.labels_may_open)

    def test_published_online_decisions_stop(self) -> None:
        self.assertTrue(build_certificate(0, 1959, 0.005).stop_before_labels)
        self.assertTrue(build_certificate(0, 2690, 0.005).stop_before_labels)

    def test_invalid_counts_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            clopper_pearson_upper(-1, 10)
        with self.assertRaises(ValueError):
            clopper_pearson_upper(11, 10)
        with self.assertRaises(ValueError):
            clopper_pearson_upper(0, 0)


class DeterministicBoundTests(unittest.TestCase):
    def test_cluster_disagreement(self) -> None:
        self.assertFalse(cluster_disagrees([{1, 2}, {3}], [{2, 1}, {3}]))
        self.assertTrue(cluster_disagrees([{1, 2}, {3}], [{1, 2}, {4}]))

    def test_recall_bound_exhaustively_on_four_items(self) -> None:
        universe = range(4)
        subsets = [
            frozenset(item for item, keep in zip(universe, mask) if keep)
            for mask in itertools.product((False, True), repeat=4)
        ]
        targets = [subset for subset in subsets if subset]
        for candidates_a, candidates_b, target_set in itertools.product(subsets, subsets, targets):
            difference, bound = recall_difference_bound(candidates_a, candidates_b, target_set)
            self.assertLessEqual(difference, bound + 1e-15)
            if candidates_a == candidates_b:
                self.assertEqual(difference, 0.0)


if __name__ == "__main__":
    unittest.main()
