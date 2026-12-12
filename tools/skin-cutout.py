# 从三视图（白底、左边是正视图）里抠出正视图：去掉参考虚线和标签，留下角色本身。
# 用法：python3 skin-cutout.py 三视图.png 输出.png 左边界x 右边界x [nopockets]（白裙子用 nopockets，不挖白色空隙）
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out, x0, x1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = np.array(Image.open(src).convert('RGB')).astype(np.float32)[85:930, x0:x1]
H, W, _ = im.shape
mn, mx = im.min(2), im.max(2)
white = (mn >= 238) & (mx - mn <= 14)
# erase guide dashes: thin horizontal marks with white 3px above and below
up = np.roll(white, 4, 0); dn = np.roll(white, -4, 0)
thin = (~white) & up & dn
# only rows that are guide rows (many thin pixels across the crop)
rowcount = thin.sum(1)
guide = np.zeros(H, bool)
for y in range(H):
    if rowcount[max(0,y-2):y+3].sum() > 60: guide[y] = True
dash = thin & guide[:, None]
dash = nd.binary_dilation(dash, iterations=1) & ~nd.binary_erosion(~white, iterations=3)
im[dash] = 255
mn, mx = im.min(2), im.max(2)
whiteish = (mn >= 244) & (mx - mn <= 8)
lab, n = nd.label(whiteish)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
wh2 = (mn >= 240) & (mx - mn <= 10)
lab2, n2 = nd.label(wh2)
POCKETS = len(sys.argv) < 6 or sys.argv[5] != "nopockets"
for i, sl in enumerate(nd.find_objects(lab2) if POCKETS else [], 1):
    comp = lab2[sl] == i
    if comp.sum() < 150: continue
    sub = im[sl][comp]
    if sub.min(1).mean() >= 248 and (sub.max(1) - sub.min(1)).mean() < 2:
        bg[sl] |= comp
fg = ~bg
# keep the character: biggest component (+ any big ones)
lf, nf = nd.label(fg)
sizes = nd.sum(fg, lf, range(1, nf + 1))
keep = [i + 1 for i, s in enumerate(sizes) if s >= max(sizes) * 0.02]
fg = np.isin(lf, keep)
bg = ~fg
alpha = fg.astype(np.float32)
band = bg & nd.binary_dilation(fg, iterations=2)
ref = nd.minimum_filter(mn, size=5)
a = np.clip((255 - mn) / np.maximum(255 - ref, 40), 0, 1)
alpha[band] = a[band]
edge_fg = fg & nd.binary_dilation(bg, iterations=2)
alpha[edge_fg] = a[edge_fg]
safe = np.maximum(alpha, 1e-3)[..., None]
col = np.clip((im - (1 - alpha[..., None]) * 255) / safe, 0, 255)
col = np.where(alpha[..., None] > 0.98, im, col)
rgba = np.dstack([col, alpha * 255]).astype(np.uint8)
ys, xs = np.where(alpha > 0.05)
rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(rgba).save(out)
print(out, rgba.shape, 'kept', len(keep), 'of', nf)
