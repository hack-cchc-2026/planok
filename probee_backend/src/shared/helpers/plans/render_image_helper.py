import io

from PIL import Image, ImageOps

from src.shared.helpers.plans.render_pdf_page_helper import MAX_SIDE_PX
from src.shared.helpers.plans.rendered_sheet import RenderedSheet


def render_image(data: bytes, max_side: int = MAX_SIDE_PX) -> RenderedSheet:
    """Una foto o un escaneo del plano: se endereza según su EXIF, se reduce y se guarda como PNG."""
    with Image.open(io.BytesIO(data)) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    image.thumbnail((max_side, max_side))

    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return RenderedSheet(png=buffer.getvalue(), width=image.width, height=image.height)
