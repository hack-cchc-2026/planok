from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.layer_discipline_enum import LayerDiscipline

# Lo que se puede subir como lámina o capa: PDF, imagen o DXF de texto (DWG no se puede dibujar aquí).
SHEET_SOURCE_KINDS = frozenset({FileKind.PDF, FileKind.JPEG, FileKind.PNG, FileKind.WEBP, FileKind.DXF})
MAX_SHEET_LEVELS = 200
MAX_SHEET_ZONES = 300
MIN_LEVEL, MAX_LEVEL = -20, 200

SHEET_NOT_FOUND_MESSAGE = "No se encontró la lámina"
LAYER_NOT_FOUND_MESSAGE = "No se encontró la capa"
UNSUPPORTED_SHEET_MESSAGE = "Sube la lámina en PDF, JPG, PNG, WEBP o DXF de texto. Un DWG se exporta antes a DXF o PDF."
SHEET_ARCHIVED_MESSAGE = "El proyecto está archivado: no se pueden cambiar sus láminas ni recintos"
SHEET_UNREADABLE_MESSAGE = "No se pudo dibujar el archivo"
ZONE_IN_USE_MESSAGE = "El recinto «{name}» tiene partidas asignadas: quítaselas antes de borrarlo"
SHEET_IN_USE_MESSAGE = "La lámina tiene recintos con partidas asignadas: quítaselas antes de borrarla"
ZONE_OUTSIDE_MESSAGE = "El recinto «{name}» queda fuera de la lámina"
ZONE_DUPLICATE_MESSAGE = "Hay dos recintos con el mismo identificador"
WORK_ITEM_NOT_FOUND_MESSAGE = "No se encontró la partida"
ZONE_NOT_FOUND_MESSAGE = "No se encontró el recinto"

# Color de las líneas de una capa DXF: se superpone a la planta en el navegador con "multiplicar".
LAYER_COLORS: dict[LayerDiscipline, tuple[int, int, int]] = {
    LayerDiscipline.ELECTRICAL: (217, 119, 6),
    LayerDiscipline.PLUMBING: (37, 99, 235),
    LayerDiscipline.STRUCTURE: (190, 24, 93),
    LayerDiscipline.OTHER: (22, 163, 74),
}
