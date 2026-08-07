#!/usr/bin/env python3
"""
prep_photo.py — turn a normal portrait photo into a high-contrast,
background-free grayscale source image ready for ASCII conversion.

Usage:
    python scripts/prep_photo.py source-photo.jpg
Output:
    prepped-source.png  (grayscale, white background, contrast-boosted)
"""
import sys
import numpy as np
import cv2
from PIL import Image
from rembg import remove


def prep(in_path: str, out_path: str = "prepped-source.png") -> None:
    # 1. Remove the background so the subject is isolated on transparency.
    img = Image.open(in_path).convert("RGB")
    no_bg = remove(img)  # RGBA, background alpha=0

    # 2. Composite onto pure white so background maps to the blank end
    #    of the ASCII ramp (white -> space character).
    white_bg = Image.new("RGBA", no_bg.size, (255, 255, 255, 255))
    composited = Image.alpha_composite(white_bg, no_bg).convert("RGB")

    # 3. Boost local contrast with CLAHE so a flatly-lit face gets real
    #    highlights/shadows instead of converting to a dark blob.
    gray = cv2.cvtColor(np.array(composited), cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    contrasted = clahe.apply(gray)

    Image.fromarray(contrasted).save(out_path)
    print(f"wrote {out_path} ({contrasted.shape[1]}x{contrasted.shape[0]})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python scripts/prep_photo.py <source-photo.jpg>")
        sys.exit(1)
    prep(sys.argv[1])
