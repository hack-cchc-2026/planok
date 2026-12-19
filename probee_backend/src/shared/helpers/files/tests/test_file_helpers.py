import io

import pytest
from PIL import Image

from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.calculate_perceptual_hash_helper import calculate_perceptual_hash
from src.shared.helpers.files.detect_file_kind_helper import detect_file_kind
from src.shared.helpers.files.sanitize_filename_helper import sanitize_filename
from src.shared.helpers.files.sign_file_url_helper import sign_file_url, verify_file_signature
from src.shared.helpers.files.summarize_file_helper import summarize_file

SAMPLE_DXF = b"""0
SECTION
2
HEADER
9
$ACADVER
1
AC1027
0
ENDSEC
0
SECTION
2
TABLES
0
TABLE
2
LAYER
0
LAYER
2
MUROS
0
LAYER
2
PUERTAS
0
ENDTAB
0
ENDSEC
0
SECTION
2
ENTITIES
0
LINE
8
MUROS
0
LINE
8
MUROS
0
CIRCLE
8
PUERTAS
0
ENDSEC
0
EOF
"""


def build_png(color: tuple[int, int, int], size: tuple[int, int] = (64, 48)) -> bytes:
    buffer = io.BytesIO()
    image = Image.new("RGB", size, color)
    for x in range(size[0] // 2):
        image.putpixel((x, x % size[1]), (255, 255, 255))
    image.save(buffer, format="PNG")
    return buffer.getvalue()


class TestDetectFileKind:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("data", "kind"),
        [
            (b"\xff\xd8\xff\xe0rest", FileKind.JPEG),
            (b"\x89PNG\r\n\x1a\nrest", FileKind.PNG),
            (b"RIFF\x00\x00\x00\x00WEBPVP8", FileKind.WEBP),
            (b"%PDF-1.7\n", FileKind.PDF),
            (b"AC1032\x00\x00", FileKind.DWG),
            (SAMPLE_DXF, FileKind.DXF),
        ],
    )
    def test_detects_supported_kinds_by_signature(self, data: bytes, kind: FileKind):
        assert detect_file_kind(data) == kind

    @pytest.mark.unit
    def test_rejects_unknown_content(self):
        assert detect_file_kind(b"MZ\x90\x00 executable") is None
        assert detect_file_kind(b"<html>hola</html>") is None


class TestSummarizeFile:
    @pytest.mark.unit
    def test_reads_dxf_version_layers_and_entities(self):
        summary = summarize_file(FileKind.DXF, SAMPLE_DXF)

        assert summary["version"] == "AutoCAD 2013"
        assert summary["layers"] == ["MUROS", "PUERTAS"]
        assert summary["entityCounts"] == {"LINE": 2, "CIRCLE": 1}

    @pytest.mark.unit
    def test_reads_dwg_version(self):
        assert summarize_file(FileKind.DWG, b"AC1032rest")["version"] == "AutoCAD 2018 o posterior"

    @pytest.mark.unit
    def test_counts_pdf_pages(self):
        data = b"%PDF-1.4 /Type /Pages /Type /Page x /Type/Page y"
        assert summarize_file(FileKind.PDF, data)["pages"] == 2


class TestPerceptualHash:
    @pytest.mark.unit
    def test_same_image_in_other_format_keeps_the_hash(self):
        png = build_png((40, 90, 160))
        buffer = io.BytesIO()
        Image.open(io.BytesIO(png)).convert("RGB").save(buffer, format="JPEG", quality=95)

        assert calculate_perceptual_hash(png) == calculate_perceptual_hash(buffer.getvalue())
        assert len(calculate_perceptual_hash(png) or "") == 16

    @pytest.mark.unit
    def test_unreadable_image_returns_none(self):
        assert calculate_perceptual_hash(b"no es imagen") is None


class TestSanitizeFilename:
    @pytest.mark.unit
    def test_removes_paths_and_symbols(self):
        assert sanitize_filename("../../etc/pla<no>.dxf") == "pla_no_.dxf"
        assert sanitize_filename("") == "archivo"


class TestSignedFileUrl:
    @pytest.mark.unit
    def test_valid_signature_is_accepted_until_it_expires(self):
        url = sign_file_url("/api", "secret", "t1", "f1", 1_000)
        signature = url.split("sig=")[1]

        assert verify_file_signature("secret", "t1", "f1", 1_000, signature, 999)
        assert not verify_file_signature("secret", "t1", "f1", 1_000, signature, 1_001)
        assert not verify_file_signature("secret", "t2", "f1", 1_000, signature, 999)
