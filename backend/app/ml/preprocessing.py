from io import BytesIO

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.errors import APIError

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def load_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(BytesIO(data))
        if image.format not in ALLOWED_FORMATS:
            raise APIError(415, "UNSUPPORTED_MEDIA_TYPE", "รองรับเฉพาะ JPEG, PNG และ WebP")
        if image.width * image.height > 40_000_000:
            raise APIError(413, "FILE_TOO_LARGE", "ภาพมีจำนวนพิกเซลมากเกินไป")
        return ImageOps.exif_transpose(image).convert("RGB")
    except UnidentifiedImageError:
        raise APIError(400, "INVALID_IMAGE", "ไฟล์ภาพไม่ถูกต้อง กรุณาเลือกไฟล์ภาพใหม่")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise APIError(400, "INVALID_IMAGE", "ไฟล์ภาพไม่ถูกต้อง กรุณาเลือกไฟล์ภาพใหม่")


def preprocess(image: Image.Image, config: dict) -> np.ndarray:
    short, crop = config["resize_short_side"], config["crop_size"]
    ratio = short / min(image.size)
    size = tuple(max(short, round(side * ratio)) for side in image.size)
    image = image.resize(size, Image.Resampling.BILINEAR)
    left, top = (image.width - crop) // 2, (image.height - crop) // 2
    image = image.crop((left, top, left + crop, top + crop))
    array = np.asarray(image, dtype=np.float32) / 255.0
    array = (array - np.array(config["mean"], np.float32)) / np.array(config["std"], np.float32)
    return array.transpose(2, 0, 1)[np.newaxis].astype(np.float32)  # NCHW
