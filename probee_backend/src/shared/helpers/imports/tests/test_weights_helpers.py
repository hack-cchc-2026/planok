import pytest

from src.shared.helpers.imports.allocate_largest_remainder_helper import allocate_largest_remainder
from src.shared.helpers.imports.calculate_activity_weights_helper import calculate_activity_weights


@pytest.mark.unit
class TestAllocateLargestRemainder:
    def test_sums_exactly_10000(self):
        weights = allocate_largest_remainder([1, 1, 1])

        assert weights == [3334, 3333, 3333]
        assert sum(weights) == 10_000

    def test_gives_the_missing_units_to_the_largest_remainders(self):
        assert allocate_largest_remainder([0.1, 0.25, 0.65], total=7) == [1, 2, 4]

    def test_without_positive_shares_everything_is_zero(self):
        assert allocate_largest_remainder([0, 0]) == [0, 0]

    def test_many_uneven_shares_still_sum_10000(self):
        weights = allocate_largest_remainder([index * 1.37 + 0.11 for index in range(110)])

        assert sum(weights) == 10_000


@pytest.mark.unit
class TestCalculateActivityWeights:
    def test_splits_each_chapter_cost_by_duration(self):
        weights = calculate_activity_weights(
            [("1", 10), ("1", 30), ("2", 5), (None, 50)],
            {"1": 600, "2": 400},
        )

        assert weights == [1500, 4500, 4000, 0]

    def test_activities_without_duration_share_their_chapter_equally(self):
        assert calculate_activity_weights([("1", 0), ("1", 0)], {"1": 100}) == [5000, 5000]

    def test_a_chapter_without_cost_weighs_zero(self):
        assert calculate_activity_weights([("1", 10), ("9", 10)], {"1": 100}) == [10_000, 0]
