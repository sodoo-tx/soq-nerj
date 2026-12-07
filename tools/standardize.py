"""
NERJ product image standardizer.
Takes transparent cutouts (made by ComfyUI BiRefNet workflow, tools/comfy/cutout_template.json)
and places them on the shared ComfyUI-generated dark studio backdrop in ONE standard format:
  - 1216 x 832 (same ratio as the original soap-dish studio render)
  - product centered, floating, fitted into the same box
  - soft contact shadow under it
Also exports a transparent cutout (for motion / hero / FB templates).

Usage:  python -I tools/standardize.py
Add a new product: put its cutout PNG in assets/src/cutouts and add a line to JOBS.
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
OUT = ROOT / "site" / "img" / "products"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1216, 832
BOX_W, BOX_H = 640, 470       # every product is fitted into this box
CENTER_X, BOTTOM_Y = W // 2, 600
SHADOW_Y = 676                 # floor line (light pool of the backdrop)

JOBS = {
    # output name = CODE-slug (code matches site/js/products.js)
    "H01-soap-sink":           "nerj_cut_soap_sink_00002_.png",
    "H01-soap-sink-2":    "nerj_cut_soap_sponge_00001_.png",
    "H02-soap-wall":           "nerj_cut_soap_wall_00001__clean.png",
    "C01-bankhar":      "nerj_cut_custom_bankhar_00001__clean.png",
    "C02-horse":        "nerj_cut_custom_horse_00001_.png",
    "C03-paw":          "nerj_cut_custom_paw_holes.png",
}
# Household products use the owner's ORIGINAL renders (assets/src/renders) as the main image.
# For these only the transparent -cut.webp (used by FB templates) is written.
KEEP_ORIGINAL = {"H01-soap-sink", "H01-soap-sink-2", "H02-soap-wall"}


def fit(cut: Image.Image) -> Image.Image:
    cut = cut.crop(cut.getchannel("A").getbbox())
    s = min(BOX_W / cut.width, BOX_H / cut.height)
    return cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)


def shadow(width: int) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    sw, sh = int(width * 0.86), 46
    d.ellipse([CENTER_X - sw // 2, SHADOW_Y - sh // 2, CENTER_X + sw // 2, SHADOW_Y + sh // 2], fill=(0, 0, 0, 200))
    return layer.filter(ImageFilter.GaussianBlur(26))


def main():
    bg = Image.open(SRC / "backdrop_v2.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    for slug, fname in JOBS.items():
        cut = Image.open(SRC / "cutouts" / fname).convert("RGBA")
        prod = fit(cut)
        # tiny contrast lift so metal pops on dark
        rgb = ImageEnhance.Contrast(prod.convert("RGB")).enhance(1.06)
        prod = Image.merge("RGBA", (*rgb.split(), prod.getchannel("A")))

        if slug in KEEP_ORIGINAL:
            cutout = prod.copy(); cutout.thumbnail((900, 900), Image.LANCZOS)
            cutout.save(OUT / f"{slug}-cut.webp", "WEBP", quality=90, method=6)
            print("ok", slug, "(cutout only, original render kept)")
            continue
        canvas = bg.copy()
        canvas.alpha_composite(shadow(prod.width))
        x, y = CENTER_X - prod.width // 2, BOTTOM_Y - prod.height
        canvas.alpha_composite(prod, (x, y))
        canvas.convert("RGB").save(OUT / f"{slug}.webp", "WEBP", quality=88, method=6)
        canvas.convert("RGB").save(OUT / f"{slug}.jpg", "JPEG", quality=90)  # for Facebook upload

        cutout = prod.copy()
        cutout.thumbnail((900, 900), Image.LANCZOS)
        cutout.save(OUT / f"{slug}-cut.webp", "WEBP", quality=90, method=6)
        print("ok", slug)


if __name__ == "__main__":
    main()
