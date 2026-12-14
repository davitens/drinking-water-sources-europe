"""Read SGU RR 2025:01 figure 8 (groundwater dependence class per kommun) for every SE LAU unit.

python3 -I sgu_fig8.py FIG.png LAU.shp OUT.csv

1. classify each image pixel to the 5 legend colours (nearest colour, within a distance);
2. register the image to the LAU polygons (EPSG:3006): grid-search an axis-aligned affine transform that maximises
   the overlap of rasterised kommun land and coloured pixels (legend and scale bar masked out);
3. per kommun, the class held by the most pixels inside the polygon eroded by 2 px; share of that class and pixel
   count written so doubtful reads can be flagged.
"""
import sys

import geopandas as gpd
import numpy as np
from PIL import Image
from rasterio import features
from rasterio.transform import Affine
from scipy import ndimage

fig, lau_path, out = sys.argv[1:4]
CRS = sys.argv[4] if len(sys.argv) > 4 else "EPSG:3006"
PAL = np.array([[200, 200, 200], [178, 178, 248], [100, 100, 240], [0, 0, 200], [0, 0, 90]])
a = np.asarray(Image.open(fig).convert("RGB")).astype(int)
d = ((a[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
cls = d.argmin(-1) + 1
cls[d.min(-1) > 45 ** 2] = 0
# keep only the big connected map; drops the legend patches and text
lab, n = ndimage.label(cls > 0)
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.flatnonzero(sizes > 2000))
cls_all = cls.copy()  # unfiltered: islands (Öland) are small components; the legend lies outside SE polygons
cls[~keep] = 0
H, W = cls.shape
ys, xs = np.nonzero(cls)
print("image", W, H, "map bbox px", xs.min(), xs.max(), ys.min(), ys.max())

lau = gpd.read_file(lau_path)
lau = lau[lau["CNTR_CODE"] == "SE"].to_crs(CRS).reset_index(drop=True)
minx, miny, maxx, maxy = lau.total_bounds
land = cls > 0


def score(t):
    r = features.rasterize(((g, 1) for g in lau.geometry), out_shape=(H, W), transform=t, fill=0, dtype="uint8") > 0
    return (r & land).sum() / (r | land).sum()


# start: bbox fit
sx = (maxx - minx) / (xs.max() - xs.min() + 1)
sy = (maxy - miny) / (ys.max() - ys.min() + 1)
best = (minx - xs.min() * sx, maxy + ys.min() * sy, sx, sy)
bs = score(Affine(best[2], 0, best[0], 0, -best[3], best[1]))
print("start IoU", round(bs, 4))
for step in [0.02, 0.01, 0.005, 0.0025, 0.001]:
    improved = True
    while improved:
        improved = False
        x0, y0, sx, sy = best
        for cand in [(x0 + k * step * W * sx, y0, sx, sy) for k in (-1, 1)] + \
                    [(x0, y0 + k * step * H * sy, sx, sy) for k in (-1, 1)] + \
                    [(x0, y0, sx * (1 + k * step), sy) for k in (-1, 1)] + \
                    [(x0, y0, sx, sy * (1 + k * step)) for k in (-1, 1)]:
            s = score(Affine(cand[2], 0, cand[0], 0, -cand[3], cand[1]))
            if s > bs:
                bs, best, improved = s, cand, True
    print("step", step, "IoU", round(bs, 4))
t = Affine(best[2], 0, best[0], 0, -best[3], best[1])
print("transform", t, "m/px", best[2], best[3])

rows = []
ids = features.rasterize(((g, i + 1) for i, g in enumerate(lau.geometry)), out_shape=(H, W), transform=t, fill=0,
                         dtype="int32")
for i, r in lau.iterrows():
    m = ids == i + 1
    inner = ndimage.binary_erosion(m, iterations=2)
    use = inner if (inner & (cls_all > 0)).sum() >= 15 else m
    v = cls_all[use & (cls_all > 0)]
    if len(v) == 0:
        rows.append((r["LAU_ID"], r["LAU_NAME"], 0, 0.0, 0, int(m.sum())))
        continue
    counts = np.bincount(v, minlength=6)
    k = int(counts.argmax())
    rows.append((r["LAU_ID"], r["LAU_NAME"], k, round(counts[k] / len(v), 3), len(v), int(m.sum())))
import pandas as pd
df = pd.DataFrame(rows, columns=["lau_id", "name", "sgu_class", "class_share", "class_px", "polygon_px"])
df.to_csv(out, index=False)
print(df["sgu_class"].value_counts().sort_index().to_string())
# overlay for a visual check
ov = (np.asarray(Image.open(fig).convert("RGB")) * 0.6).astype(np.uint8)
edge = ndimage.morphological_gradient(ids, size=2) > 0
ov[edge] = [255, 0, 0]
Image.fromarray(ov).save(out.replace(".csv", "_overlay.png"))
