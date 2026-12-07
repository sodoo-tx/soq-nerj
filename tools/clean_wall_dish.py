"""Wall soap dish: remove bathroom-wall pixels seen through the slots (non-copper colour, tray area only)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
CUT = Path(__file__).resolve().parent.parent / "assets" / "src" / "cutouts"
im = np.asarray(Image.open(CUT / "nerj_cut_soap_wall_00001_.png").convert("RGBA")).astype(np.float32)
r, g, b, a = (im[..., i] for i in range(4))
ys, _ = np.nonzero(a > 10); y0, y1 = ys.min(), ys.max()
band = np.zeros(a.shape, bool); band[y0:int(y0 + 0.62 * (y1 - y0)), :] = True   # tray only, not the mounting tab
copper = ((r - b) > 38) & (r > g)
bg = band & ~copper & (a > 10) & ((r + g + b) / 3 > 70)       # dark shadow under the lip stays
bg = ndimage.binary_opening(bg, iterations=1)
bg &= ~ndimage.binary_dilation(a < 10, iterations=3)          # keep the outer rim intact
m = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
im[..., 3] = a * (1 - np.asarray(m, np.float32) / 255)
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(CUT / "nerj_cut_soap_wall_00001__clean.png")
print("ok wall dish cleaned")
