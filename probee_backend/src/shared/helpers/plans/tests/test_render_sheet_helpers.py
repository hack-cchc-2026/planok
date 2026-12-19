import io

import pytest
from PIL import Image

from src.shared.helpers.plans.render_dxf_helper import render_dxf
from src.shared.helpers.plans.render_image_helper import render_image
from src.shared.helpers.plans.render_pdf_page_helper import count_pdf_pages, render_pdf_page
from src.shared.helpers.plans.tests.drawing_support import (
    build_dxf,
    build_jpeg,
    build_pdf,
    build_specialty_layer,
    build_unit_plan,
)


def open_png(png: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(png))
    assert image.format == "PNG"
    return image


@pytest.mark.unit
class TestRenderPdfPage:
    def test_counts_pages_and_renders_one_with_the_long_side_at_2400(self):
        pdf = build_pdf(2)

        sheet = render_pdf_page(pdf, 2)

        assert count_pdf_pages(pdf) == 2
        assert (sheet.width, sheet.height) == (2400, 1696)
        assert open_png(sheet.png).size == (2400, 1696)

    def test_a_page_that_does_not_exist_is_an_error(self):
        with pytest.raises(ValueError, match="tiene 2 páginas"):
            render_pdf_page(build_pdf(2), 3)


@pytest.mark.unit
class TestRenderImage:
    def test_reduces_a_large_photo_to_png(self):
        sheet = render_image(build_jpeg())

        assert (sheet.width, sheet.height) == (2400, 1800)
        assert sheet.proposed_zones == []


@pytest.mark.unit
class TestRenderDxf:
    def test_draws_the_plan_as_png(self):
        sheet = render_dxf(build_dxf())

        image = open_png(sheet.png)
        assert image.size == (sheet.width, sheet.height)
        assert max(sheet.width, sheet.height) == 2400
        # Algo quedó dibujado: no es una imagen en blanco.
        assert image.convert("L").getextrema()[0] < 100

    def test_proposes_one_zone_per_room_text_in_its_grid_cell(self):
        sheet = render_dxf(build_dxf())
        zones = {zone["name"]: zone["floorPlan"] for zone in sheet.proposed_zones}

        assert list(zones) == ["DEPTO X01", "PASILLO", "DEPTO X02"]
        first, corridor, last = zones["DEPTO X01"], zones["PASILLO"], zones["DEPTO X02"]
        assert first["width"] == pytest.approx(corridor["width"]) == pytest.approx(last["width"])
        assert first["left"] < corridor["left"] < last["left"]
        assert first["left"] + first["width"] == pytest.approx(corridor["left"])
        assert first["top"] == pytest.approx(corridor["top"])

    def test_a_binary_dxf_is_rejected_with_a_clear_message(self):
        with pytest.raises(ValueError, match="binario"):
            render_dxf(b"AutoCAD Binary DXF\r\n\x1a\x00")


@pytest.mark.unit
class TestDxfZonesFromWallsAndOutlines:
    def test_a_unit_spans_the_grid_cells_that_no_wall_separates(self):
        sheet = render_dxf(build_unit_plan())

        zones = {zone["name"]: zone["floorPlan"] for zone in sheet.proposed_zones}

        assert zones["DEPTO X01"]["width"] == pytest.approx(zones["DEPTO X02"]["width"] * 2, rel=0.01)

    def test_takes_closed_outlines_without_grid_and_skips_long_notes(self):
        sheet = render_dxf(build_unit_plan())

        assert [zone["name"] for zone in sheet.proposed_zones] == ["DEPTO X01", "DEPTO X02"]


@pytest.mark.unit
class TestDxfLayer:
    def test_a_layer_uses_the_frame_of_its_sheet_and_leaves_out_the_architecture(self):
        sheet = render_dxf(build_unit_plan())

        layer = render_dxf(build_specialty_layer(), frame=tuple(sheet.frame), line_color=(217, 119, 6))
        image = Image.open(io.BytesIO(layer.png)).convert("RGB")

        assert (layer.width, layer.height, layer.proposed_zones) == (sheet.width, sheet.height, [])
        assert (0, 0, 0) not in {color for _count, color in image.getcolors(maxcolors=10_000)}
