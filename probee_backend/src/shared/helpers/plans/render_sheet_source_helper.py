from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.plans.render_dxf_helper import render_dxf
from src.shared.helpers.plans.render_image_helper import render_image
from src.shared.helpers.plans.render_pdf_page_helper import render_pdf_page
from src.shared.helpers.plans.rendered_sheet import RenderedSheet


def render_sheet_source(kind: FileKind, data: bytes, page: int | None) -> RenderedSheet:
    """Convierte la página de un PDF, una imagen o un DXF en la imagen de la lámina. ValueError si no se puede."""
    if kind == FileKind.PDF:
        return render_pdf_page(data, page or 1)
    if kind == FileKind.DXF:
        return render_dxf(data)
    return render_image(data)
