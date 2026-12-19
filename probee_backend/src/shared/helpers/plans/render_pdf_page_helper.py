import io

import pypdfium2 as pdfium

from src.shared.helpers.plans.rendered_sheet import RenderedSheet

# Lado mayor de la imagen: alcanza para leer cotas sin pesar demasiado en el navegador.
MAX_SIDE_PX = 2400


def count_pdf_pages(data: bytes) -> int:
    document = pdfium.PdfDocument(data)
    try:
        return len(document)
    finally:
        document.close()


def render_pdf_page(data: bytes, page_number: int, max_side: int = MAX_SIDE_PX) -> RenderedSheet:
    """Dibuja una página (desde 1) como PNG. Falla con ValueError si la página no existe."""
    document = pdfium.PdfDocument(data)
    try:
        if page_number < 1 or page_number > len(document):
            raise ValueError(f"El PDF tiene {len(document)} páginas; no existe la página {page_number}.")
        page = document[page_number - 1]
        width_pt, height_pt = page.get_size()
        scale = max_side / max(width_pt, height_pt)
        image = page.render(scale=scale, fill_color=(255, 255, 255, 255)).to_pil().convert("RGB")
        page.close()
    finally:
        document.close()

    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return RenderedSheet(png=buffer.getvalue(), width=image.width, height=image.height)
