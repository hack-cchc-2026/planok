"""Páginas de un PDF para el modelo: el texto si la página lo trae, si no una imagen de la página."""

import io
from dataclasses import dataclass

import pypdfium2

# Menos de esto en una página es una página escaneada (o vacía): se envía su imagen.
MIN_PAGE_TEXT_CHARS = 40
# Ancho de la imagen de una página escaneada: legible para el modelo sin pesar de más.
PAGE_IMAGE_WIDTH = 1600


@dataclass(frozen=True)
class PdfPage:
    number: int
    text: str
    # PNG de la página cuando no trae texto.
    image: bytes | None = None


def read_pdf_pages(data: bytes, max_pages: int) -> tuple[list[PdfPage], int]:
    """(páginas leídas, total de páginas). Lee hasta `max_pages`. ValueError si el PDF no se puede abrir."""
    try:
        document = pypdfium2.PdfDocument(data)
    except pypdfium2.PdfiumError as error:
        raise ValueError("El PDF no se puede abrir") from error
    try:
        total = len(document)
        pages: list[PdfPage] = []
        for index in range(min(total, max_pages)):
            page = document[index]
            text = page.get_textpage().get_text_bounded().strip()
            if len(text) >= MIN_PAGE_TEXT_CHARS:
                pages.append(PdfPage(number=index + 1, text=text))
                continue
            width = page.get_width() or PAGE_IMAGE_WIDTH
            bitmap = page.render(scale=PAGE_IMAGE_WIDTH / width)
            buffer = io.BytesIO()
            bitmap.to_pil().convert("RGB").save(buffer, format="PNG", optimize=True)
            pages.append(PdfPage(number=index + 1, text=text, image=buffer.getvalue()))
        return pages, total
    finally:
        document.close()


def describe_pages(pages: list[PdfPage]) -> list[dict]:
    """Bloques del mensaje al modelo: «Página N» seguido de su texto o de su imagen."""
    blocks: list[dict] = []
    for page in pages:
        if page.image is None:
            blocks.append({"text": f"--- Página {page.number} ---\n{page.text}"})
        else:
            blocks.append({"text": f"--- Página {page.number} (imagen) ---"})
            blocks.append({"image": {"format": "png", "source": {"bytes": page.image}}})
    return blocks
