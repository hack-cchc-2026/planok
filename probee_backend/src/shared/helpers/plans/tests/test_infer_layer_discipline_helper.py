import pytest

from src.shared.enums.layer_discipline_enum import LayerDiscipline
from src.shared.helpers.plans.infer_layer_discipline_helper import infer_layer_discipline


class TestInferLayerDiscipline:
    @pytest.mark.parametrize(
        ("filename", "expected"),
        [
            ("ELEC-01_Instalación_Eléctrica.dxf", LayerDiscipline.ELECTRICAL),
            ("SAN-01_Agua_potable_y_alcantarillado.dxf", LayerDiscipline.PLUMBING),
            ("EST-01_Estructura_y_fundaciones.dxf", LayerDiscipline.STRUCTURE),
            ("Climatizacion.dxf", LayerDiscipline.OTHER),
        ],
    )
    def test_reads_the_discipline_from_the_file_name(self, filename, expected):
        assert infer_layer_discipline(filename) == expected
