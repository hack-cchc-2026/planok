"""Criterios desde las especialidades: reglas sobre DXF reducidos del Mirador, asignación y respuesta del modelo."""

from dataclasses import dataclass, field

import pytest

from src.shared.enums.criteria_method_enum import CriteriaMethod
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.shared.helpers.criteria.assign_criteria_helper import assign_criteria, drop_repeated
from src.shared.helpers.criteria.criteria_model_prompt_helper import parse_criteria_reply
from src.shared.helpers.criteria.drawing_code_helper import drawing_code
from src.shared.helpers.criteria.propose_drawing_criteria_helper import propose_layer_criteria, propose_reference_criteria
from src.shared.helpers.criteria.spanish_list_helper import describe_codes
from src.shared.helpers.criteria.summarize_drawing_helper import summarize_drawing
from src.shared.helpers.criteria.tests.mirador_drawings_support import (
    build_electrical,
    build_plumbing,
    build_section,
    build_single_line,
    build_structure,
)


@dataclass
class Item:
    id: str
    name: str
    level: int | None
    chapter: str | None = None
    kind: str = "pago"
    criteria: list = field(default_factory=list)


def floor_items(*levels: int) -> list[Item]:
    items = [Item("G1", "Instalación de faena", None, "OBRAS PROVISORIAS")]
    for level in levels:
        items += [
            Item(f"OG{level}", f"Obra gruesa piso {level} (muros + losa)", level, "OBRA GRUESA"),
            Item(f"IE{level}", f"Instalaciones embutidas (sanitarias, eléctricas, gas) piso {level}", level, "TERMINACIONES"),
            Item(f"AR{level}", f"Ventanas, puertas, muebles y artefactos piso {level}", level, "TERMINACIONES"),
            Item(f"PI{level}", f"Pisos, quincallería y aseo piso {level}", level, "TERMINACIONES"),
        ]
    return items


def texts(drafts) -> list[str]:
    return [draft.text for draft in drafts]


class TestRules:
    def test_electrical_layer_counts_boards_lights_and_outlets_with_their_codes(self):
        drafts = propose_layer_criteria("ELE-01", summarize_drawing(build_electrical()))

        assert texts(drafts) == [
            "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01",
            "12 centros de alumbrado instalados según ELE-01",
            "10 enchufes instalados según ELE-01",
            "Canalización embutida completa según ELE-01",
        ]
        assert drafts[0].source_ref == "ELE-01 · EL-TABL"
        assert {draft.discipline for draft in drafts} == {CriterionDiscipline.ELECTRICAL}

    def test_plumbing_layer_names_the_fixtures_and_the_shafts(self):
        drafts = propose_layer_criteria("SAN-01", summarize_drawing(build_plumbing()))

        assert texts(drafts) == [
            "Red de agua fría y caliente instalada según SAN-01",
            "Descargas y alcantarillado instalados según SAN-01",
            "5 artefactos sanitarios conectados según SAN-01: 2 inodoros, 2 lavamanos y 1 lavaplatos",
            "2 shafts sanitarios con medidor de agua según SAN-01",
        ]

    def test_structure_layer_lists_walls_with_thickness_slabs_and_notes(self):
        drafts = propose_layer_criteria("EST-01", summarize_drawing(build_structure()))

        assert texts(drafts) == [
            "Muros M-1 (20 cm), M-2 (20 cm), M-3 (20 cm) y M-4 (25 cm) según EST-01",
            "3 losas L-1 a L-3 de 15 cm según EST-01",
            "Hormigón H30 según EST-01",
            "Acero de refuerzo A630-420H según EST-01",
        ]
        assert drafts[2].source_ref == "EST-01 · notas"

    def test_the_architecture_of_the_sheet_gives_no_criteria(self):
        assert propose_layer_criteria("ARQ-01", summarize_drawing(build_section())) == []

    def test_single_line_diagram_gives_circuits_and_protections(self):
        drafts = propose_reference_criteria("ELE-02", summarize_drawing(build_single_line()))

        assert texts(drafts) == [
            "Circuitos C1 a C3 rotulados en cada tablero según unilineal ELE-02",
            "Automáticos y diferenciales de 30 mA según el cuadro de cargas de ELE-02",
        ]

    def test_section_gives_the_finished_floor_level_of_each_floor(self):
        drafts = propose_reference_criteria("ARQ-03", summarize_drawing(build_section()))

        assert [(draft.level, draft.text) for draft in drafts] == [
            (1, "Piso terminado a nivel NPT +0,00 según ARQ-03"),
            (2, "Piso terminado a nivel NPT +2,55 según ARQ-03"),
            (3, "Piso terminado a nivel NPT +5,10 según ARQ-03"),
        ]

    def test_rejects_a_binary_dxf(self):
        with pytest.raises(ValueError, match="binario"):
            summarize_drawing(b"AutoCAD Binary DXF\r\n\x1a\x00")

    @pytest.mark.parametrize(
        ("filename", "code"),
        [("ELE-01_Planta_Electrica.dxf", "ELE-01"), ("san_1 planta.dxf", "SAN-01"), ("planta.dxf", "Eléctrica")],
    )
    def test_drawing_code_comes_from_the_file_name(self, filename, code):
        assert drawing_code(filename, "Eléctrica") == code

    def test_codes_are_a_range_only_when_consecutive(self):
        assert (describe_codes(["C3", "C1", "C2", "C1"]), describe_codes(["M-1", "M-4", "M-3"])) == (
            "C1 a C3",
            "M-1, M-3 y M-4",
        )


class TestAssignment:
    def test_each_criterion_goes_to_the_matching_activity_of_every_floor_of_the_sheet(self):
        drafts = (
            propose_layer_criteria("ELE-01", summarize_drawing(build_electrical()))[:1]
            + propose_layer_criteria("SAN-01", summarize_drawing(build_plumbing()))[2:3]
            + propose_layer_criteria("EST-01", summarize_drawing(build_structure()))[:1]
        )

        pairs = assign_criteria(drafts, floor_items(2, 3, 4), [2, 3])

        assert [(item.id, draft.text.split(" ")[0]) for item, draft in pairs] == [
            ("IE2", "8"),
            ("IE3", "8"),
            ("AR2", "5"),
            ("AR3", "5"),
            ("OG2", "Muros"),
            ("OG3", "Muros"),
        ]

    def test_a_section_level_only_goes_to_its_floor_if_the_sheet_covers_it(self):
        drafts = propose_reference_criteria("ARQ-03", summarize_drawing(build_section()))

        pairs = assign_criteria(drafts, floor_items(1, 2, 3), [2, 3])

        assert [item.id for item, _ in pairs] == ["PI2", "PI3"]

    def test_control_items_and_missing_activities_get_nothing(self):
        items = [Item("H1", "Hito: instalaciones embutidas piso 2", 2, kind="control")]
        drafts = propose_layer_criteria("ELE-01", summarize_drawing(build_electrical()))

        assert assign_criteria(drafts, items, [2]) == []

    def test_model_criteria_keep_their_activity_only_if_it_exists_on_the_floors(self):
        drafts = parse_criteria_reply(
            '{"criteria": [{"workItemId": "IE2", "text": "Tablero TD-01 con rótulo", "discipline": "electrica", "source": "ELE-01"},'
            '{"workItemId": "NO-EXISTE", "text": "Otro criterio", "source": "ELE-01"},'
            '{"workItemId": "IE9", "text": "Fuera del piso", "source": "ELE-01"}]}'
        )

        pairs = assign_criteria(drafts, floor_items(2, 9), [2])

        assert [(item.id, draft.method) for item, draft in pairs] == [("IE2", CriteriaMethod.MODEL)]

    def test_drops_criteria_already_in_the_activity_already_proposed_or_repeated(self):
        items = floor_items(2)
        items[2].criteria = ["8 TABLEROS TD-01 a TD-08 instalados y rotulados según ELE-01"]
        drafts = propose_layer_criteria("ELE-01", summarize_drawing(build_electrical()))
        pairs = assign_criteria(drafts + drafts, items, [2])

        kept, repeated = drop_repeated(pairs, {("IE2", "12 centros de alumbrado instalados segun ele 01")})

        assert texts(draft for _, draft in kept) == [
            "10 enchufes instalados según ELE-01",
            "Canalización embutida completa según ELE-01",
        ]
        assert repeated == 6


class TestModelReply:
    def test_reads_the_json_inside_text_and_skips_invalid_criteria(self):
        reply = (
            "Aquí van:\n```json\n"
            '{"criteria": [{"workItemId": "IE2", "text": "Circuitos C1 a C6 según ELE-02", "discipline": "electrica", "source": "ELE-02"},'
            '{"workItemId": "IE2", "text": "no", "source": "ELE-02"},'
            '{"workItemId": "IE2", "text": "Prueba de presión de agua", "discipline": "magia", "source": "Ficha · memoria sanitaria"},'
            '{"text": "Sin partida", "source": "SAN-01"},'
            '{"workItemId": "OG2", "text": "Hormigón H30 en muros", "discipline": "estructura", "source": "Ficha · memoria de cálculo"}]}\n```'
        )

        drafts = parse_criteria_reply(reply)

        assert [(draft.work_item_id, draft.text, draft.source_kind.value) for draft in drafts] == [
            ("IE2", "Circuitos C1 a C6 según ELE-02", "capa"),
            ("OG2", "Hormigón H30 en muros", "memoria"),
        ]

    @pytest.mark.parametrize("reply", ["", "No puedo ayudar", '{"criteria": "nada"}', "{roto", "[1, 2]"])
    def test_without_a_criteria_list_the_reply_is_unreadable(self, reply):
        assert parse_criteria_reply(reply) is None
