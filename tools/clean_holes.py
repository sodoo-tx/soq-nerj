"""
Remove leftover photo background that shows THROUGH cut-out holes/slots
(BiRefNet keeps the outside clean but often keeps what is visible inside holes).

Rules:
  copper : copper is always saturated -> grey (low saturation) pixels are background.
           Limited to a row band (`rows`) so highlights on tabs/edges are not touched.
  flat   : stainless on a white photo -> only LARGE connected, bright, colourless, smooth areas
           are background (metal highlights are small and textured).

Usage: python -I tools/clean_holes.py   -> writes assets/src/cutouts/<name>_clean.png
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

CUT = Path(__file__).resolve().parent.parent / "assets" / "src" / "cutouts"

JOBS = {
    # file                                  rule      params
    # wall soap dish is handled by tools/clean_wall_dish.py (copper-colour rule works better there)
    "nerj_cut_custom_bankhar_00001_.png":  ("flat",   dict(min_area=900, protect=[(395, 270, 500, 390)]))  # keep bright metal on the head,
}


def smooth_map(gray, r=2):
    mean = ndimage.uniform_filter(gray, 2 * r + 1)
    sq = ndimage.uniform_filter(gray * gray, 2 * r + 1)
    return np.sqrt(np.clip(sq - mean * mean, 0, None))


for name, (rule, p) in JOBS.items():
    src = CUT / name
    im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
    rgb, a = im[..., :3], im[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    ys, xs = np.nonzero(a > 10)
    y0, y1 = ys.min(), ys.max()

    if rule == "copper":
        bg = (sat < p["t"]) & (mx > 60)
        lo, hi = p["rows"]
        band = np.zeros_like(bg)
        band[int(y0 + lo * (y1 - y0)):int(y0 + hi * (y1 - y0)), :] = True
        bg &= band
    else:
        gray = rgb.mean(-1)
        cand = (gray > 228) & (sat < 0.05) & (smooth_map(gray) < 1.6) & (a > 10)
        cand = ndimage.binary_opening(cand, iterations=1)
        lab, n = ndimage.label(cand)
        sizes = ndimage.sum(cand, lab, range(1, n + 1))
        bg = np.isin(lab, 1 + np.nonzero(sizes >= p["min_area"])[0])
        bg = ndimage.binary_closing(bg, iterations=2)
        bg = ndimage.binary_dilation(bg, iterations=1)
        for x0, py0, x1, py1 in p.get("protect", []):
            bg[py0:py1, x0:x1] = False

    mask = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im[..., 3] = a * (1 - np.asarray(mask, dtype=np.float32) / 255)
    out = CUT / name.replace(".png", "_clean.png")
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(out)
    print("ok", out.name, f"removed {bg[a > 10].mean() * 100:.1f}% of product px")
