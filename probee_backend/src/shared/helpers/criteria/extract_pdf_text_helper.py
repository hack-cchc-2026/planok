import pypdfium2


def extract_pdf_text(data: bytes, max_chars: int) -> str:
    """Texto de un PDF con capa de texto (la ficha y sus memorias). Vacío si no se puede leer."""
    try:
        document = pypdfium2.PdfDocument(data)
    except pypdfium2.PdfiumError:
        return ""
    parts: list[str] = []
    try:
        for page in document:
            text_page = page.get_textpage()
            parts.append(text_page.get_text_range())
            if sum(len(part) for part in parts) >= max_chars:
                break
    finally:
        document.close()
    return "\n".join(parts)[:max_chars].strip()
