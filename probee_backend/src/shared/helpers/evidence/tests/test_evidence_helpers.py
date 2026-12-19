import json
from datetime import timezone

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.helpers.evidence.analyze_photo_upload_helper import analyze_photo_upload
from src.shared.helpers.evidence.build_photo_storage_key_helper import (
    build_photo_storage_key,
)
from src.shared.helpers.evidence.compute_dhash_helper import compute_dhash
from src.shared.helpers.evidence.compute_sha256_helper import compute_sha256
from src.shared.helpers.evidence.detect_image_content_type_helper import (
    detect_image_content_type,
)
from src.shared.helpers.evidence.is_valid_photo_key_helper import is_valid_photo_key
from src.shared.helpers.evidence.parse_criteria_met_helper import parse_criteria_met
from src.shared.helpers.evidence.parse_photos_meta_helper import parse_photos_meta
from src.shared.helpers.evidence.tests.evidence_support import (
    build_gradient_image_bytes,
    build_noise_image_bytes,
    build_uploaded_photo,
)
from src.shared.helpers.rules.calculate_hamming_distance_helper import (
    calculate_hamming_distance,
)

MAX_BYTES = 5_000_000
URL_PREFIX = "/api/photos"


class TestComputeSha256:
    @pytest.mark.unit
    def test_matches_the_known_digest_of_an_empty_input(self):
        assert compute_sha256(b"") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


class TestComputeDhash:
    @pytest.mark.unit
    def test_is_a_16_character_hexadecimal_string(self):
        dhash = compute_dhash(build_noise_image_bytes(1))

        assert len(dhash) == 16
        int(dhash, 16)

    @pytest.mark.unit
    def test_is_stable_for_the_same_image(self):
        content = build_noise_image_bytes(2)

        assert compute_dhash(content) == compute_dhash(content)

    @pytest.mark.unit
    def test_survives_recompression_with_a_small_distance(self):
        original = build_gradient_image_bytes(quality=95)
        recompressed = build_gradient_image_bytes(quality=30)

        distance = calculate_hamming_distance(compute_dhash(original), compute_dhash(recompressed))

        assert original != recompressed
        assert distance <= 5

    @pytest.mark.unit
    def test_different_images_have_different_hashes(self):
        assert compute_dhash(build_noise_image_bytes(10)) != compute_dhash(build_noise_image_bytes(11))

    @pytest.mark.unit
    def test_flipped_gradient_is_far_away(self):
        distance = calculate_hamming_distance(
            compute_dhash(build_gradient_image_bytes()),
            compute_dhash(build_gradient_image_bytes(reverse=True)),
        )

        assert distance > 5


class TestDetectImageContentType:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("image_format", "expected"),
        [("JPEG", "image/jpeg"), ("PNG", "image/png"), ("WEBP", "image/webp")],
    )
    def test_detects_supported_formats(self, image_format: str, expected: str):
        assert detect_image_content_type(build_noise_image_bytes(3, image_format)) == expected

    @pytest.mark.unit
    @pytest.mark.parametrize("content", [b"", b"not an image", b"GIF89a" + b"\x00" * 20])
    def test_rejects_other_content(self, content: bytes):
        assert detect_image_content_type(content) is None

    @pytest.mark.unit
    def test_rejects_unsupported_image_formats(self):
        assert detect_image_content_type(build_noise_image_bytes(3, "BMP")) is None


class TestPhotoKeys:
    @pytest.mark.unit
    def test_builds_a_random_key_with_the_right_extension(self):
        first_key = build_photo_storage_key("image/jpeg")
        second_key = build_photo_storage_key("image/jpeg")

        assert first_key.endswith(".jpg")
        assert first_key != second_key
        assert is_valid_photo_key(first_key)

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "key",
        ["../secret.jpg", "abc.jpg", "a" * 32 + ".exe", "A" * 32 + ".jpg", "a" * 32 + ".jpg/x", ""],
    )
    def test_rejects_malformed_keys(self, key: str):
        assert not is_valid_photo_key(key)


class TestParsePhotosMeta:
    @pytest.mark.unit
    def test_parses_a_valid_list(self):
        raw = json.dumps([
            {"hash": "aa", "lat": -33.4, "lon": -70.5, "capturedAt": "2026-12-18T10:00:00.000Z"},
            {"hash": "bb", "lat": None, "lon": None, "capturedAt": "2026-12-18T11:00:00-03:00"},
        ])

        photos_meta = parse_photos_meta(raw)

        assert [meta.hash for meta in photos_meta] == ["aa", "bb"]
        assert photos_meta[1].lat is None

    @pytest.mark.unit
    def test_treats_a_naive_date_as_utc(self):
        raw = json.dumps([{"hash": "aa", "lat": None, "lon": None, "capturedAt": "2026-12-18T10:00:00"}])

        assert parse_photos_meta(raw)[0].captured_at.tzinfo == timezone.utc

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "raw",
        [
            "not json",
            "{}",
            json.dumps([{"hash": "aa", "capturedAt": "ayer"}]),
            json.dumps([{"hash": "aa", "lat": 123, "lon": 0, "capturedAt": "2026-12-18T10:00:00Z"}]),
            json.dumps([{"lat": 0, "lon": 0, "capturedAt": "2026-12-18T10:00:00Z"}]),
        ],
    )
    def test_rejects_invalid_values(self, raw: str):
        with pytest.raises(BadRequestException) as error:
            parse_photos_meta(raw)

        assert error.value.field == "photosMeta"


class TestParseCriteriaMet:
    @pytest.mark.unit
    def test_parses_a_list_of_text(self):
        assert parse_criteria_met('["Fijas", "Sin daño"]') == ["Fijas", "Sin daño"]

    @pytest.mark.unit
    @pytest.mark.parametrize("raw", ["x", '{"a": 1}', "[1, 2]", '"Fijas"'])
    def test_rejects_anything_else(self, raw: str):
        with pytest.raises(BadRequestException) as error:
            parse_criteria_met(raw)

        assert error.value.field == "criteriaMet"


class TestAnalyzePhotoUpload:
    @pytest.mark.unit
    def test_analyzes_a_valid_photo(self):
        content = build_noise_image_bytes(4)

        analyzed = analyze_photo_upload(build_uploaded_photo(content), MAX_BYTES, URL_PREFIX)

        assert analyzed.photo.hash == compute_sha256(content)
        assert analyzed.photo.perceptual_hash == compute_dhash(content)
        assert analyzed.photo.url == f"{URL_PREFIX}/{analyzed.key}"
        assert analyzed.content_type == "image/jpeg"

    @pytest.mark.unit
    def test_accepts_an_uppercase_declared_hash(self):
        content = build_noise_image_bytes(5)
        uploaded = build_uploaded_photo(content, declared_hash=compute_sha256(content).upper())

        assert analyze_photo_upload(uploaded, MAX_BYTES, URL_PREFIX).photo.hash == compute_sha256(content)

    @pytest.mark.unit
    def test_rejects_a_hash_that_does_not_match(self):
        uploaded = build_uploaded_photo(build_noise_image_bytes(6), declared_hash="0" * 64)

        with pytest.raises(BadRequestException) as error:
            analyze_photo_upload(uploaded, MAX_BYTES, URL_PREFIX)

        assert (error.value.field, error.value.message) == ("photos", "La foto se alteró al subirla")

    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("content", "message"),
        [
            (b"", "Una de las fotos está vacía"),
            (b"not an image", "Solo se aceptan imágenes JPEG, PNG o WebP"),
        ],
    )
    def test_rejects_empty_and_non_image_files(self, content: bytes, message: str):
        with pytest.raises(BadRequestException) as error:
            analyze_photo_upload(build_uploaded_photo(content), MAX_BYTES, URL_PREFIX)

        assert error.value.message == message

    @pytest.mark.unit
    def test_rejects_a_photo_over_the_size_limit(self):
        uploaded = build_uploaded_photo(build_noise_image_bytes(7))

        with pytest.raises(BadRequestException) as error:
            analyze_photo_upload(uploaded, 100, URL_PREFIX)

        assert error.value.message == "Una de las fotos supera el tamaño permitido"
