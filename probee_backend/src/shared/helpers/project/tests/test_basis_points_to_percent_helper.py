import pytest

from src.shared.helpers.project.basis_points_to_percent_helper import basis_points_to_percent


class TestBasisPointsToPercent:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("basis_points", "percent"),
        [(0, 0.0), (2700, 27.0), (3333, 33.33), (-3200, -32.0), (10000, 100.0), (1, 0.01)],
    )
    def test_converts_hundredths_of_a_point_to_a_percentage(self, basis_points, percent):
        assert basis_points_to_percent(basis_points) == percent
