import pytest

from src.shared.enums.zone_match_confidence_enum import ZoneMatchConfidence
from src.shared.helpers.plans.suggest_zone_assignments_helper import (
    SuggestionWorkItem,
    SuggestionZone,
    suggest_zone_assignments,
)

ZONES = [
    SuggestionZone("z-hall", "HALL ACCESO"),
    SuggestionZone("z-booth", "SALA CABINA TÉCNICA"),
    SuggestionZone("z-wc", "RECINTO BAÑOS"),
    SuggestionZone("z-store", "BODEGA"),
    SuggestionZone("z-stalls", "SALA PLATEA"),
    SuggestionZone("z-stage", "SALA ESCENARIO"),
    SuggestionZone("z-exits", "SALA SALIDA DE EMERGENCIA"),
]

EXPECTED = {
    "Puertas de acceso principal (doble hoja)": "z-hall",
    "Piso porcelanato del hall": "z-hall",
    "Mesón de recepción y acreditación": "z-hall",
    "Señalética de ingreso": "z-hall",
    "Canalización y consola de audio/video": "z-booth",
    "Artefactos sanitarios de baños": "z-wc",
    "Cerámica de muros y pisos de baños": "z-wc",
    "Estantería y puerta de bodega": "z-store",
    "Radier y afinado de piso de platea": "z-stalls",
    "Luminarias de platea": "z-stalls",
    "Difusores de climatización": "z-stalls",
    "Alfombra o piso técnico de platea": "z-stalls",
    "Mobiliario: 22 mesas y 176 sillas": "z-stalls",
    "Estructura y tarima del escenario (NPT +0,60)": "z-stage",
    "Escaleras laterales del escenario": "z-stage",
    "Pantalla de proyección": "z-stage",
    "Parlantes y cableado de escenario": "z-stage",
    "Iluminación escénica": "z-stage",
    "Puerta de emergencia con barra antipánico (eje 4/D)": "z-exits",
    "Salida lateral eje 1 y señalética de evacuación": "z-exits",
}


class TestSuggestZoneAssignments:
    @pytest.mark.unit
    @pytest.mark.parametrize(("name", "zone_id"), list(EXPECTED.items()))
    def test_assigns_each_event_center_work_item_to_its_room(self, name, zone_id):
        [suggestion] = suggest_zone_assignments([SuggestionWorkItem("P", name)], ZONES)

        assert (suggestion.zone_id, suggestion.confidence != ZoneMatchConfidence.NONE) == (zone_id, True)

    @pytest.mark.unit
    @pytest.mark.parametrize("name", ["Instalación de faenas y cierros provisorios", "Excavación y movimiento de tierras", "Trazado y niveles", "Fundaciones corridas y radier base"])
    def test_leaves_generic_work_items_without_a_room(self, name):
        [suggestion] = suggest_zone_assignments([SuggestionWorkItem("P", name)], ZONES)

        assert (suggestion.zone_id, suggestion.confidence) == (None, ZoneMatchConfidence.NONE)

    @pytest.mark.unit
    def test_a_name_that_matches_the_room_name_is_high_confidence(self):
        [suggestion] = suggest_zone_assignments([SuggestionWorkItem("P", "Luminarias de platea")], ZONES)

        assert (suggestion.zone_id, suggestion.confidence) == ("z-stalls", ZoneMatchConfidence.HIGH)

    @pytest.mark.unit
    def test_without_rooms_nothing_is_assigned(self):
        [suggestion] = suggest_zone_assignments([SuggestionWorkItem("P", "Luminarias de platea")], [])

        assert suggestion.zone_id is None
