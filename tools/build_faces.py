"""Paint per-face images for GM Jeremy's Psychedelic Dice (60s flower power).

Uses the standard Dice So Nice! meshes (tools/dsn-meshes.json, extracted with
extract_dsn_meshes.py): each face pixel maps to a 3D point, so the wavy rainbow
bands (outlined in black like stained glass) flow across edges. Each face gets
a cream bezel, flower-power art behind the number (daisies, smiling sun, peace
sign, third eye, mushrooms, heart sunglasses) and a centred cream number with a
heavy black outline.
"""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = json.load(open(os.path.join(HERE, "dsn-meshes.json")))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
T, SS = 256, 3
W = T * SS
MAG, ORA, YEL, GRN, BLU, PUR, RED, PINK = (214, 40, 140), (250, 120, 30), (252, 200, 40), (90, 170, 60), (40, 120, 210), (110, 40, 150), (230, 50, 60), (240, 110, 180)
BANDS = [MAG, ORA, YEL, GRN, BLU, PUR, PINK, RED]
CREAM, INK = (248, 236, 210), (20, 12, 20)

LABELS = {
    "d6":   [str(i) for i in range(1, 7)],
    "d8":   [str(i) for i in range(1, 9)],
    "d10":  [str(i) for i in range(1, 10)] + ["0"],
    "d12":  [str(i) for i in range(1, 13)],
    "d20":  [str(i) for i in range(1, 21)],
    "d100": ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"],
}
MESH_OF = {"d100": "d10"}
DOTTED = {"d8", "d10", "d12", "d20"}

def rand_dir(rng):
    z = rng.uniform(-1, 1); a = rng.uniform(0, 2 * math.pi); r = math.sqrt(1 - z * z)
    return np.array([r * math.cos(a), r * math.sin(a), z])

def design(seed):
    rng = random.Random(seed)
    return rand_dir(rng), [(rand_dir(rng) * rng.uniform(2.5, 6), rng.uniform(0, 6.3), rng.uniform(0.08, 0.16)) for _ in range(5)], rng.randrange(8)

def paint_3d(P, d):
    """Wavy rainbow bands with black outlines, continuous in 3D."""
    axis, warps, shift = d
    U = P / np.linalg.norm(P, axis=-1, keepdims=True)
    f = U @ axis + sum(a * np.sin(U @ k + ph) for k, ph, a in warps)
    width = 0.16
    q = f / width
    idx = (np.floor(q).astype(int) + shift) % len(BANDS)
    rgb = np.array(BANDS, float)[idx]
    frac = q - np.floor(q)
    line = (frac < 0.07) | (frac > 0.93)
    rgb[line] = INK
    return rgb

# ---------------- face art ----------------
def daisy(dr, cx, cy, R, petal, center):
    for i in range(12):
        a = i * math.pi / 6
        px, py = cx + math.cos(a) * R * 0.58, cy + math.sin(a) * R * 0.58
        e = [(px + math.cos(a) * R * 0.42 * math.cos(t) - math.sin(a) * R * 0.17 * math.sin(t),
              py + math.sin(a) * R * 0.42 * math.cos(t) + math.cos(a) * R * 0.17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)]
        dr.polygon(e, fill=petal, outline=INK, width=max(2, int(R * 0.03)))
    dr.ellipse([cx - R * 0.28, cy - R * 0.28, cx + R * 0.28, cy + R * 0.28], fill=center, outline=INK, width=max(2, int(R * 0.04)))

def sun(dr, cx, cy, R):
    for i in range(16):
        a = i * math.pi / 8; c = [BLU, PUR, MAG, ORA][i % 4]
        dr.polygon([(cx + math.cos(a - 0.12) * R * 0.45, cy + math.sin(a - 0.12) * R * 0.45), (cx + math.cos(a) * R, cy + math.sin(a) * R),
                    (cx + math.cos(a + 0.12) * R * 0.45, cy + math.sin(a + 0.12) * R * 0.45)], fill=c, outline=INK, width=max(2, int(R * 0.025)))
    r = R * 0.45
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL, outline=INK, width=max(2, int(R * 0.04)))
    for s in (-1, 1):
        dr.arc([cx + s * r * 0.4 - r * 0.2, cy - r * 0.25, cx + s * r * 0.4 + r * 0.2, cy + r * 0.05], 20, 160, fill=INK, width=max(2, int(R * 0.035)))
    dr.arc([cx - r * 0.3, cy, cx + r * 0.3, cy + r * 0.45], 20, 160, fill=INK, width=max(2, int(R * 0.035)))

def peace(dr, cx, cy, R):
    w = max(3, int(R * 0.16))
    for col, ww in ((INK, w + max(4, int(R * 0.08))), (YEL, w)):
        dr.ellipse([cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8], outline=col, width=ww)
        dr.line([(cx, cy - R * 0.8), (cx, cy + R * 0.8)], fill=col, width=ww)
        dr.line([(cx, cy), (cx - R * 0.57, cy + R * 0.57)], fill=col, width=ww)
        dr.line([(cx, cy), (cx + R * 0.57, cy + R * 0.57)], fill=col, width=ww)

def eye(dr, cx, cy, R):
    for i in range(9):
        a = math.pi + i * math.pi / 8
        dr.line([(cx + math.cos(a) * R * 0.7, cy + math.sin(a) * R * 0.5), (cx + math.cos(a) * R * 0.95, cy + math.sin(a) * R * 0.72)], fill=YEL, width=max(3, int(R * 0.07)))
    pts = [(cx + R * math.cos(t), cy + R * 0.45 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)]
    pts = [(x, cy + (y - cy) * max(0.0, 1 - abs((x - cx) / R) ** 2) ** 0.3) for x, y in pts]
    dr.polygon(pts, fill=CREAM, outline=INK, width=max(3, int(R * 0.05)))
    ir = R * 0.32
    dr.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=BLU, outline=INK, width=max(2, int(R * 0.04)))
    sp = [(cx + (ir * 0.85 * t) * math.cos(t * 14), cy + (ir * 0.85 * t) * math.sin(t * 14)) for t in np.linspace(0.05, 1, 60)]
    dr.line(sp, fill=INK, width=max(2, int(R * 0.025)))

def mushroom(dr, cx, cy, R, cap, spots):
    dr.rounded_rectangle([cx - R * 0.2, cy - R * 0.05, cx + R * 0.2, cy + R * 0.9], radius=int(R * 0.12), fill=CREAM, outline=INK, width=max(2, int(R * 0.04)))
    dr.pieslice([cx - R * 0.85, cy - R * 0.75, cx + R * 0.85, cy + R * 0.45], 180, 360, fill=cap, outline=INK, width=max(2, int(R * 0.04)))
    dr.line([(cx - R * 0.85, cy - R * 0.15), (cx + R * 0.85, cy - R * 0.15)], fill=INK, width=max(2, int(R * 0.04)))
    for sx, sy, sr in ((-0.45, -0.38, 0.13), (0.0, -0.55, 0.12), (0.45, -0.38, 0.13), (-0.2, -0.26, 0.08), (0.22, -0.26, 0.08)):
        dr.ellipse([cx + (sx - sr) * R, cy + (sy - sr) * R, cx + (sx + sr) * R, cy + (sy + sr) * R], fill=spots, outline=INK, width=max(1, int(R * 0.025)))

def glasses(dr, cx, cy, R):
    def heart(x, y, s, col):
        pts = [(x + s * 16 * math.sin(t) ** 3 / 17, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, 2 * math.pi, 40)]
        dr.polygon(pts, fill=col, outline=INK, width=max(2, int(s * 0.06)))
    for s in (-1, 1):
        x = cx + s * R * 0.48
        dr.polygon([(x - R * 0.42, cy - R * 0.3), (x + R * 0.42, cy - R * 0.36), (x + R * 0.36, cy + R * 0.28), (x - R * 0.36, cy + R * 0.28)], fill=PINK, outline=INK, width=max(3, int(R * 0.05)))
        heart(x, cy, R * 0.3, BLU); heart(x, cy, R * 0.15, ORA)
    dr.line([(cx - R * 0.08, cy - R * 0.2), (cx + R * 0.08, cy - R * 0.2)], fill=INK, width=max(3, int(R * 0.06)))

ART = ["daisy", "sun", "peace", "eye", "mushroom", "glasses", "daisy", "mushroom_blue"]

def number(img, x, y, text, size):
    f = ImageFont.truetype(FONT, int(size))
    d = ImageDraw.Draw(img)
    d.text((x, y), text, font=f, fill=CREAM, anchor="mm", stroke_width=max(4, int(size * 0.12)), stroke_fill=INK)

def bezel(dr, px, py, cx, cy):
    pts = np.c_[px, py]; ang = np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx); pts = pts[np.argsort(ang)]
    inset = [((x - cx) * 0.95 + cx, (y - cy) * 0.95 + cy) for x, y in pts]
    w = max(3, int(W * 0.012))
    dr.line(inset + [inset[0]], fill=INK, width=w * 2, joint="curve")
    dr.line(inset + [inset[0]], fill=CREAM, width=w, joint="curve")

def layout(n, mesh):
    edge = 1 if mesh == "d10" else 2
    total = n + edge; per = math.ceil(math.sqrt(total))
    ts = 2 ** math.ceil(math.log2(math.sqrt(total) * 256))
    return edge, per, 256 / ts

def centroid(px, py, cx, cy):
    hp = np.c_[px, py]; hp = hp[np.argsort(np.arctan2(hp[:, 1] - cy, hp[:, 0] - cx))]
    x0, y0 = hp[:, 0], hp[:, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    cr = x0 * y1 - x1 * y0; A = cr.sum() / 2
    return float(((x0 + x1) * cr).sum() / (6 * A)), float(((y0 + y1) * cr).sum() / (6 * A))

def build(die, seed):
    mesh = MESH_OF.get(die, die); m = MESHES[mesh]
    pos = np.array(m["pos"]).reshape(-1, 3); uv = np.array(m["uv"]).reshape(-1, 2)
    R = np.linalg.norm(pos, axis=1).max()
    labels = LABELS[die]; edge, per, tuv = layout(len(labels), mesh)
    d = design(seed); rng = random.Random(seed + 1)
    faces = {}
    for tri in m["tris"]:
        c = uv[tri].mean(0); col, row = int(c[0] // tuv), int(c[1] // tuv); k = row * per + col
        if k >= edge: faces.setdefault(k, set()).update(tri)
    os.makedirs(f"{OUT}/faces/{die}", exist_ok=True)
    arts = (ART * 4)[:len(labels)]; rng.shuffle(arts)
    for k, vids in sorted(faces.items()):
        vids = sorted(vids); col, row = k % per, k // per
        px = (uv[vids, 0] - col * tuv) / tuv * W; py = (uv[vids, 1] - row * tuv) / tuv * W
        M, *_ = np.linalg.lstsq(np.c_[px, py, np.ones(len(vids))], pos[vids], rcond=None)
        ys, xs = np.mgrid[0:W, 0:W] + 0.5
        P = (np.stack([xs, ys, np.ones_like(xs)], -1) @ M) / R
        img = Image.fromarray(np.clip(paint_3d(P, d), 0, 255).astype(np.uint8), "RGB"); dr = ImageDraw.Draw(img)
        mx, my = float(px.mean()), float(py.mean())
        cx, cy = centroid(px, py, mx, my)
        r = float(np.min(np.linalg.norm(np.c_[px, py] - [cx, cy], axis=1)))
        j = k - edge; art = arts[j]; A = r * 0.78
        if art == "daisy": daisy(dr, cx, cy, A, rng.choice([ORA, MAG, PINK]), YEL)
        elif art == "sun": sun(dr, cx, cy, A)
        elif art == "peace": peace(dr, cx, cy, A * 0.85)
        elif art == "eye": eye(dr, cx, cy, A)
        elif art == "mushroom": mushroom(dr, cx, cy, A * 0.8, RED, YEL)
        elif art == "mushroom_blue": mushroom(dr, cx, cy, A * 0.8, BLU, CREAM)
        elif art == "glasses": glasses(dr, cx, cy, A)
        bezel(dr, px, py, mx, my)
        label = labels[j]; text = label + ("." if die in DOTTED and label in ("6", "9") else "")
        size = r * (0.6 if len(label) == 1 else 0.46) * (1.2 if mesh == "d10" else 1.0)
        number(img, cx, cy, text, size)
        img.resize((T, T), Image.LANCZOS).save(f"{OUT}/faces/{die}/{label}.png")
    return len(faces)

def d4_texture():
    g = np.linspace(-0.6, 0.6, W); X, Y = np.meshgrid(g, g)
    img = Image.fromarray(np.clip(paint_3d(np.stack([X, Y, np.full_like(X, 0.8)], -1), design(1967)), 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(img)
    daisy(dr, W / 2, W * 0.56, W * 0.17, MAG, YEL)
    img.resize((512, 512), Image.LANCZOS).save(f"{OUT}/textures/d4-pattern.png")

for i, die in enumerate(LABELS):
    print(die, build(die, 1967 + i * 3), "faces")
d4_texture()
