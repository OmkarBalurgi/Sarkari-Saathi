import io

from PIL import Image, ImageOps

from .config import MAX_IMAGE_SIDE


def prepare_image(raw: bytes) -> bytes:
    """Fix phone rotation, downscale and re-encode as JPEG so uploads are small and fast."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85)
    return out.getvalue()
