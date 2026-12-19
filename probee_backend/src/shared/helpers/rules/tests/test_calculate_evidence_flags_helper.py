from datetime import timedelta

import pytest

from src.shared.enums.flag_enum import Flag
from src.shared.helpers.rules.calculate_evidence_flags_helper import (
    calculate_evidence_flags,
)
from src.shared.helpers.rules.tests.rules_support import (
    CENTER_LAT,
    GEOFENCE,
    build_instant,
    build_photo,
)


class TestCalculateEvidenceFlags:
    @pytest.mark.unit
    def test_clean_photo_has_no_flags(self):
        photos = [build_photo()]

        flags = calculate_evidence_flags(photos, build_instant(17, 13), GEOFENCE, [])

        assert flags == []

    @pytest.mark.unit
    def test_photo_outside_the_radius_is_out_of_zone(self):
        photos = [build_photo(lat=CENTER_LAT + 0.018)]

        flags = calculate_evidence_flags(photos, build_instant(17, 13), GEOFENCE, [])

        assert flags == [Flag.OUT_OF_ZONE]

    @pytest.mark.unit
    def test_photo_inside_the_radius_is_in_zone(self):
        photos = [build_photo(lat=CENTER_LAT + 0.001)]

        flags = calculate_evidence_flags(photos, build_instant(17, 13), GEOFENCE, [])

        assert Flag.OUT_OF_ZONE not in flags

    @pytest.mark.unit
    def test_missing_latitude_or_longitude_has_no_location(self):
        photos = [build_photo(lat=None), build_photo(photo_hash="bb", lon=None)]

        flags = calculate_evidence_flags(photos, build_instant(17, 13), GEOFENCE, [])

        assert flags == [Flag.NO_LOCATION]

    @pytest.mark.unit
    def test_photo_older_than_24_hours_is_stale(self):
        captured_at = build_instant(17) - timedelta(hours=1)
        registered_at = captured_at + timedelta(hours=24, minutes=1)
        photos = [build_photo(captured_at=captured_at)]

        flags = calculate_evidence_flags(photos, registered_at, GEOFENCE, [])

        assert flags == [Flag.STALE_PHOTO]

    @pytest.mark.unit
    def test_photo_of_exactly_24_hours_is_not_stale(self):
        captured_at = build_instant(17)
        registered_at = captured_at + timedelta(hours=24)
        photos = [build_photo(captured_at=captured_at)]

        flags = calculate_evidence_flags(photos, registered_at, GEOFENCE, [])

        assert flags == []

    @pytest.mark.unit
    def test_same_hash_captured_before_is_repeated(self):
        earlier_photo = build_photo(photo_hash="aa", captured_at=build_instant(16))
        new_photo = build_photo(photo_hash="aa", captured_at=build_instant(17))

        flags = calculate_evidence_flags(
            [new_photo], build_instant(17, 13), GEOFENCE, [earlier_photo]
        )

        assert flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    def test_same_hash_captured_later_is_not_repeated(self):
        later_photo = build_photo(photo_hash="aa", captured_at=build_instant(18))
        new_photo = build_photo(photo_hash="aa", captured_at=build_instant(17))

        flags = calculate_evidence_flags(
            [new_photo], build_instant(17, 13), GEOFENCE, [later_photo]
        )

        assert flags == []

    @pytest.mark.unit
    def test_same_hash_captured_at_the_same_time_is_repeated(self):
        other_photo = build_photo(photo_hash="aa")
        new_photo = build_photo(photo_hash="aa")

        flags = calculate_evidence_flags(
            [new_photo], build_instant(17, 13), GEOFENCE, [other_photo]
        )

        assert flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    def test_similar_perceptual_hash_is_repeated(self):
        other_photo = build_photo(
            photo_hash="aa",
            perceptual_hash="0000000000000000",
            captured_at=build_instant(16),
        )
        new_photo = build_photo(photo_hash="bb", perceptual_hash="0000000000000003")

        flags = calculate_evidence_flags(
            [new_photo], build_instant(17, 13), GEOFENCE, [other_photo]
        )

        assert flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    def test_distant_perceptual_hash_is_not_repeated(self):
        other_photo = build_photo(
            photo_hash="aa",
            perceptual_hash="0000000000000000",
            captured_at=build_instant(16),
        )
        new_photo = build_photo(photo_hash="bb", perceptual_hash="ffffffffffffffff")

        flags = calculate_evidence_flags(
            [new_photo], build_instant(17, 13), GEOFENCE, [other_photo]
        )

        assert flags == []

    @pytest.mark.unit
    def test_duplicate_inside_the_same_evidence_flags_the_later_photo(self):
        first_photo = build_photo(photo_hash="aa", captured_at=build_instant(17, 10))
        second_photo = build_photo(photo_hash="aa", captured_at=build_instant(17, 11))

        flags = calculate_evidence_flags(
            [first_photo, second_photo], build_instant(17, 13), GEOFENCE, []
        )

        assert flags == [Flag.REPEATED_PHOTO]

    @pytest.mark.unit
    def test_flags_follow_the_enum_order_without_duplicates(self):
        photos = [
            build_photo(lat=None, captured_at=build_instant(10)),
            build_photo(photo_hash="bb", lat=None, captured_at=build_instant(10)),
        ]

        flags = calculate_evidence_flags(photos, build_instant(17), GEOFENCE, [])

        assert flags == [Flag.STALE_PHOTO, Flag.NO_LOCATION]
