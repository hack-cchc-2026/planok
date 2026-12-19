from io import BytesIO

from PIL import Image, ImageOps

from src.shared.constants.evidence_constants import DHASH_SIZE


def compute_dhash(content: bytes) -> str:
    with Image.open(BytesIO(content)) as image:
        oriented_image = ImageOps.exif_transpose(image)
        grayscale_image = oriented_image.convert("L").resize(
            (DHASH_SIZE + 1, DHASH_SIZE),
            Image.Resampling.LANCZOS,
        )

    pixels = grayscale_image.tobytes()
    bits = 0

    for row in range(DHASH_SIZE):
        for column in range(DHASH_SIZE):
            left_pixel = pixels[row * (DHASH_SIZE + 1) + column]
            right_pixel = pixels[row * (DHASH_SIZE + 1) + column + 1]

            bits = (bits << 1) | int(left_pixel > right_pixel)

    return f"{bits:0{DHASH_SIZE * DHASH_SIZE // 4}x}"
