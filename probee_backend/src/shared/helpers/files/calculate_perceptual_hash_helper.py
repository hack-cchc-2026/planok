import io

from PIL import Image

HASH_SIZE = 8


def calculate_perceptual_hash(data: bytes) -> str | None:
    """dHash de 64 bits en hexadecimal (16 caracteres). None si la imagen no se puede leer."""
    try:
        with Image.open(io.BytesIO(data)) as image:
            grayscale = image.convert("L").resize((HASH_SIZE + 1, HASH_SIZE), Image.Resampling.LANCZOS)
            pixels = list(grayscale.tobytes())
    except Exception:
        return None

    bits = 0
    for row in range(HASH_SIZE):
        for column in range(HASH_SIZE):
            left = pixels[row * (HASH_SIZE + 1) + column]
            right = pixels[row * (HASH_SIZE + 1) + column + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return f"{bits:016x}"
