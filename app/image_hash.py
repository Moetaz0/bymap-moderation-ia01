"""Perceptual hashing to spot reused images."""
from pathlib import Path

import imagehash
from PIL import Image, ImageOps

THRESHOLD = 12  # max differing bits out of 64; see report/image_evaluation.md
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def phash(image: Image.Image):
    return imagehash.phash(ImageOps.exif_transpose(image).convert("RGB"))


def build_index(folder):
    index = {}
    for path in sorted(Path(folder).glob("*")):
        if path.suffix.lower() in EXTENSIONS:
            with Image.open(path) as image:
                index[path.name] = phash(image)
    return index


def closest(image, index):
    """Return (name, distance) of the most similar known image."""
    h = phash(image)
    name = min(index, key=lambda n: h - index[n])
    return name, int(h - index[name])
