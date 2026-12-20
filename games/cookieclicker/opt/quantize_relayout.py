"""Quantize every picture to at most 4 colours and lay out a new data.bin/data.h."""
import os, sys, struct, re
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "tools")
sys.path.insert(0, TOOLS)
import pictures

SRC = os.path.join(HERE, "..", "src")
data = open(os.path.join(SRC, "data.bin"), "rb").read()
h = pictures.numbers(os.path.join(SRC, "data.h"))
names = pictures.names_of(data, h)
pics = pictures.pictures_of(data, h)

def to565(arr):
    a = arr.astype(np.uint32)
    return ((a[:, 0] >> 3) << 11) | ((a[:, 1] >> 2) << 5) | (a[:, 2] >> 3)

def quant(pl):
    """at most 4 RGBA palette entries (alpha kept as a 4th channel; 0 stays clear)."""
    pl = np.asarray(pl).astype(np.uint32)
    m = pl != 0
    if not m.any():
        return pl
    if len(np.unique(pl[m])) <= 4:
        return pl
    ys, xs = np.nonzero(pl)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    has_clear = (pl[y0:y1, x0:x1] == 0).any()
    K = 4 - (1 if has_clear else 0)
    px = pl[m]
    c = (px >> 8).astype(np.uint32)
    vec = np.stack([((c >> 11) & 31) * 255.0 / 31, ((c >> 5) & 63) * 255.0 / 63,
                    (c & 31) * 255.0 / 31, (px & 255).astype(np.float64)], axis=1)
    if len(vec) > 4000:
        vec = vec[np.random.default_rng(1).choice(len(vec), 4000, replace=False)]
    # k-means++ init
    rng = np.random.default_rng(2)
    centers = [vec[rng.integers(len(vec))]]
    for _ in range(1, K):
        d = np.min(((vec[:, None, :] - np.array(centers)[None]) ** 2).sum(2), axis=1)
        centers.append(vec[np.argmax(d)])
    C = np.array(centers)
    for _ in range(12):
        dist = ((vec[:, None, :] - C[None]) ** 2).sum(2)
        lab = dist.argmin(1)
        for k in range(K):
            sel = vec[lab == k]
            if len(sel):
                C[k] = sel.mean(0)
    # back to (rgb565 << 8 | alpha) entries
    def entry(v):
        r = int(round(v[0])); g = int(round(v[1])); b = int(round(v[2])); a = int(round(v[3]))
        return (((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)) << 8 | (255 if a > 250 else max(1, a))
    pal = np.array([entry(v) for v in C], dtype=np.uint32)
    # assign every opaque pixel to nearest palette entry (perceptual-ish, same weights)
    pv = np.stack([((c >> 11) & 31) * 255.0 / 31, ((c >> 5) & 63) * 255.0 / 63,
                   (c & 31) * 255.0 / 31, (px & 255).astype(np.float64)], axis=1)
    lab = ((pv[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
    out = np.zeros_like(pl)
    out[m] = pal[lab]
    return out

newpics = [quant(p) for p in pics]

def cookie_plane(pl):
    """the big cookie: k-means 3 on RGB (chips, dough, light) instead of the generic quantizer."""
    pl = np.asarray(pl).astype(np.uint32)
    a = (pl & 255).astype(np.float64)
    c = (pl >> 8).astype(np.uint32)
    rgb = np.stack([((c >> 11) & 31) * 255.0 / 31, ((c >> 5) & 63) * 255.0 / 63, (c & 31) * 255.0 / 31], axis=-1)
    m = a >= 128
    X = rgb[m]
    rng = np.random.default_rng(0)
    C = X[rng.choice(len(X), 3, replace=False)]
    for _ in range(25):
        lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
        for k in range(3):
            if (lab == k).any():
                C[k] = X[lab == k].mean(0)
    lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
    def entry(v):
        r, g, b = (int(round(x)) for x in v)
        return ((((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)) << 8) | 255
    pal = np.array([entry(v) for v in C], dtype=np.uint32)
    out = np.zeros_like(pl)
    out[m] = pal[lab]
    return out

newpics[names.index("COOKIE")] = cookie_plane(pics[names.index("COOKIE")])
newpics[names.index("COOKIE")] = cookie_plane(pics[names.index("COOKIE")])
# PROC_BLANK: pictures now drawn by code (src/gfx.c proc_*): drop their pixels
for _nm in ("BG_BLUE", "SHOWER1", "SHOWER2", "SHOWER3", "STARS", "FLARE", "FLARE_GOLD", "FLARE_RED"):
    newpics[names.index(_nm)] = np.zeros_like(newpics[names.index(_nm)])
print("quantized", len(newpics))

out = bytearray(pictures.MAGIC)
def put(b, align):
    while len(out) % align:
        out.append(0)
    out.extend(b)
    return len(out) - len(b)

recs, priors = pictures.lay_out(newpics, names, put)
start, end = h["OFF_ICONS"], h["OFF_IMAGES"]
while (len(out) - start) % 8:
    out.append(0)
moved = len(out) - start
rest = bytearray(data[start:end])
fonts = h["OFF_FONTS"] - start
nf = len([k for k in h if k.startswith("F_")])
for f in range(nf):
    o = struct.unpack_from("<I", rest, fonts + 4 * f)[0]
    struct.pack_into("<I", rest, fonts + 4 * f, o + moved)
out += rest
while len(out) % 4:
    out.append(0)
images = len(out)
out += pictures.records(recs)
pictures.check(newpics, bytes(out), dict(h, OFF_IMAGES=images, OFF_PRIORS=priors))

lines = []
for line in open(os.path.join(SRC, "data.h")).read().split("\n"):
    m = re.match(r"#define (OFF_\w+|DATA_SIZE) (\d+)$", line)
    if m and m.group(1) == "OFF_PRIORS":
        continue
    if m:
        v = int(m.group(2))
        k = m.group(1)
        v = images if k == "OFF_IMAGES" else len(out) if k == "DATA_SIZE" else v + moved
        if k == "OFF_IMAGES":
            lines.append(f"#define OFF_PRIORS {priors}")
        line = f"#define {k} {v}"
    lines.append(line)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
open(os.path.join(HERE, "out", "data.bin"), "wb").write(out)
open(os.path.join(HERE, "out", "data.h"), "w").write("\n".join(lines))
print(f"data.bin: {len(data)} -> {len(out)}  (pictures {start} -> {start + moved})")
