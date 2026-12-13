"""Lossless RGB foreground / grayscale background, independent of labels."""
import numpy as np
from PIL import Image, ImageOps


def composite(image, mask):
    rgb = np.asarray(image.convert('RGB'))
    mask = np.asarray(mask, dtype=bool)
    if mask.shape != rgb.shape[:2]:
        raise ValueError('Mask dimensions differ from the original crop')
    gray = np.asarray(ImageOps.grayscale(image.convert('RGB')).convert('RGB'))
    return Image.fromarray(np.where(mask[..., None], rgb, gray).astype(np.uint8))


def effective_mask(raw, box):
    raw = np.asarray(raw, dtype=bool)
    area = max((box[2]-box[0])*(box[3]-box[1]), 1e-6)
    frac = float(raw.sum()/area)
    fallback = frac < 0.05
    return (np.ones_like(raw) if fallback else raw), frac, fallback
