import pytest

from src.shared.helpers.rules.calculate_hamming_distance_helper import (
    calculate_hamming_distance,
)


class TestCalculateHammingDistance:
    @pytest.mark.unit
    def test_counts_differing_bits(self):
        assert calculate_hamming_distance("ff", "f0") == 4

    @pytest.mark.unit
    def test_identical_hashes_are_zero(self):
        distance = calculate_hamming_distance("abcdef0123456789", "abcdef0123456789")

        assert distance == 0
