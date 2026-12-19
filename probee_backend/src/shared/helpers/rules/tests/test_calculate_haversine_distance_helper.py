import pytest

from src.shared.helpers.rules.calculate_haversine_distance_helper import (
    calculate_haversine_distance,
)

METERS_PER_DEGREE_LATITUDE = 111_194.9266


class TestCalculateHaversineDistance:
    @pytest.mark.unit
    def test_points_100_meters_apart_differ_by_one_meter_or_less(self):
        latitude_offset = 100 / METERS_PER_DEGREE_LATITUDE

        distance = calculate_haversine_distance(
            -33.4489,
            -70.6693,
            -33.4489 + latitude_offset,
            -70.6693,
        )

        assert abs(distance - 100) <= 1

    @pytest.mark.unit
    def test_same_point_is_zero(self):
        distance = calculate_haversine_distance(-33.0, -70.0, -33.0, -70.0)

        assert distance == 0
