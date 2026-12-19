from datetime import date, datetime

import pytest

from src.shared.helpers.imports.parse_date_helper import parse_date
from src.shared.helpers.imports.parse_floor_helper import parse_floor
from src.shared.helpers.imports.parse_number_helper import parse_number
from src.shared.helpers.imports.parse_project_sheet_reply_helper import parse_project_sheet_reply


@pytest.mark.unit
class TestParseFloor:
    @pytest.mark.parametrize(
        ("name", "floor"),
        [
            ("Tabiquería piso 5", 5),
            ("Losa nivel -2", -2),
            ("Excavación subterráneo", -1),
            ("Muros subterráneo 2", -2),
            ("Sótano -3 radier", -3),
            ("Cerámicas 3er piso", 3),
            ("Pintura primer piso", 1),
            ("Instalación de faena", None),
        ],
    )
    def test_reads_the_floor_from_the_name(self, name, floor):
        assert parse_floor(name) == floor


@pytest.mark.unit
class TestParseNumber:
    @pytest.mark.parametrize(
        ("value", "number"),
        [(12.5, 12.5), ("1.234,5", 1234.5), ("1,234.5", 1234.5), ("13 %", 13), ("$ 2.500", 2500),
         ("0,125", 0.125), ("3.5", 3.5), ("12.500.000", 12500000), ("—", None), (None, None)],
    )
    def test_reads_numbers_written_in_several_ways(self, value, number):
        assert parse_number(value) == number


@pytest.mark.unit
class TestParseDate:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [(datetime(2027, 12, 15, 8), date(2027, 12, 15)), ("15-12-2027", date(2027, 12, 15)),
         ("15/12/27", date(2027, 12, 15)), ("2027-12-15", date(2027, 12, 15)), ("31-02-2027", None), ("sin fecha", None)],
    )
    def test_reads_excel_and_text_dates(self, value, expected):
        assert parse_date(value) == expected


@pytest.mark.unit
class TestParseProjectSheetReply:
    def test_reads_the_json_inside_a_code_block(self):
        sheet = parse_project_sheet_reply(
            'Aquí está:\n```json\n{"name": "Edificio Mirador Los Aromos", "retentionPct": 5, "startDate": "2027-01-04"}\n```'
        )

        assert (sheet.name, sheet.retention_pct, sheet.start_date) == ("Edificio Mirador Los Aromos", 5, date(2027, 1, 4))

    def test_drops_only_the_invalid_fields(self):
        sheet = parse_project_sheet_reply('{"name": "Mirador", "retentionPct": 500, "endDate": "mañana"}')

        assert (sheet.name, sheet.retention_pct, sheet.end_date) == ("Mirador", None, None)

    def test_text_without_json_is_none(self):
        assert parse_project_sheet_reply("No pude leer la ficha") is None
