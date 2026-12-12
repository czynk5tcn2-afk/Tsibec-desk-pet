# 把抠好的正视图放进 540x842 画布（脚底对齐），再画一张闭眼帧（眼睛涂成肤色，画弯弯的闭眼线）。
# 眼睛位置 EYES 是按图手量的；用法：python3 skin-frames.py 输出文件夹（读 /home/claude/work/out/<名字>_raw.png，换图时改路径）
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]
EYES = {  # raw-cutout coords: (x0, y0, x1, y1) left eye, right eye
    'gpt':    [(170, 210, 227, 253), (273, 205, 333, 250)],
    'gemini': [(158, 212, 217, 255), (267, 208, 323, 252)],
    'claude': [(152, 178, 213, 228), (263, 175, 328, 225)],
}
HAIR = {'gpt': (120, 200), 'gemini': (120, 200), 'claude': (40, 150)}
CW, CH = 540, 842          # same shape as 337x526, 1.6x
PADB, PADT = 10, 10

def hair_palette(a, rows):
    y0, y1 = rows
    reg = a[y0:y1][a[y0:y1, :, 3] > 250][:, :3]
    reg = reg[::7]
    # crude k-means
    rng = np.random.default_rng(1)
    c = reg[rng.choice(len(reg), 12, replace=False)].astype(np.float32)
    for _ in range(10):
        d = ((reg[:, None, :] - c[None]) ** 2).sum(2)
        lab = d.argmin(1)
        for k in range(len(c)):
            if (lab == k).any(): c[k] = reg[lab == k].mean(0)
    return c

def close_eyes(img, eyes, hair_rows):
    a = np.array(img).astype(np.float32)
    H, W = a.shape[:2]
    S = 4
    pal = hair_palette(a, hair_rows)
    (lx0, ly0, lx1, ly1), (rx0, ry0, rx1, ry1) = eyes
    # clean skin between the eyes, a little lower than eye centre
    mx = (lx1 + rx0) / 2; my = (ly0 + ly1 + ry0 + ry1) / 4 + (ly1 - ly0) * 0.25
    skin = np.median(a[int(my) - 3:int(my) + 3, int(mx) - 4:int(mx) + 4, :3].reshape(-1, 3), axis=0)
    yy, xx = np.mgrid[0:H, 0:W]
    dist_hair = np.sqrt(((a[..., None, :3] - pal[None, None]) ** 2).sum(3)).min(2)
    hairlike = dist_hair < 26
    out = a.copy()
    lines = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    for k, (x0, y0, x1, y1) in enumerate(eyes):
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        box = a[y0:y1, x0:x1, :3].reshape(-1, 3)
        lum = box.sum(1)
        lash = np.median(box[lum <= np.percentile(lum, 4)], axis=0)
        r = np.sqrt(((xx - cx) / (w * 0.64)) ** 2 + ((yy - cy + h * 0.06) / (h * 0.70)) ** 2)
        core = r < 0.78
        ring = (r >= 0.78) & (r < 1.0) & ~hairlike
        m = (core | ring).astype(np.float32)
        m = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))) / 255.0
        m *= (a[..., 3] > 200)
        out[..., :3] = out[..., :3] * (1 - m[..., None]) + skin * m[..., None]
        col = tuple(int(v) for v in lash) + (255,)
        pts = []
        for t in np.linspace(0, 1, 40):
            x = cx - w * 0.42 + t * w * 0.84
            y = cy + h * 0.12 - np.sin(t * np.pi) * h * 0.30
            pts.append((x * S, y * S))
        d.line(pts, fill=col, width=int(4.2 * S), joint='curve')
        rr = 2.1 * S
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=col)
        outer = pts[0] if k == 0 else pts[-1]
        dx = -1 if k == 0 else 1
        d.line([outer, (outer[0] + dx * w * 0.14 * S, outer[1] + h * 0.05 * S)], fill=col, width=int(3 * S))
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    res.alpha_composite(lines.resize((W, H), Image.LANCZOS))
    return res

def place(img):
    w, h = img.size
    s = min((CH - PADB - PADT) / h, (CW - 12) / w)
    img = img.resize((round(w * s), round(h * s)), Image.LANCZOS)
    c = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    c.alpha_composite(img, ((CW - img.width) // 2, CH - PADB - img.height))
    return c

for n, eyes in EYES.items():
    raw = Image.open(f'/home/claude/work/out/{n}_raw.png').convert('RGBA')
    place(raw).save(f'{OUT}/{n}_idle.png', optimize=True)
    place(close_eyes(raw, eyes, HAIR[n])).save(f'{OUT}/{n}_blink.png', optimize=True)
    print(n, 'done')
