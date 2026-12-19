import pytest

from src.shared.helpers.report.calculate_percentage_helper import calculate_percentage


class TestCalculatePercentage:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("part", "total", "expected"),
        [(0, 0, 0), (0, 10, 0), (10, 10, 100), (8, 11, 73), (1, 8, 13), (1, 3, 33), (2, 3, 67)],
    )
    def test_rounds_half_up_and_handles_an_empty_total(self, part, total, expected):
        assert calculate_percentage(part, total) == expected
