"""Dune: dn_rle pictures -> 4 colours (transparent kept at index 0), rows re-encoded."""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from data import nib, rle_row

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
text = open(os.path.join(SRC, "art.c"), encoding="utf-8").read()

arr_re = re.compile(r"static const (uint16_t|uint8_t) (\w+)\[(\d+)\] = \{([^}]*)\};", re.S)
arrays, spans = {}, {}
for m in arr_re.finditer(text):
    vals = [int(x) for x in m.group(4).replace("\n", "").split(",") if x.strip()]
    arrays[m.group(2)] = vals
    spans[m.group(2)] = (m.start(), m.end(), m.group(1))

rle_re = re.compile(r"const dn_rle (\w+) = \{(\d+), (\d+), (\w+), (\w+), (\w+)\};")
pics = rle_re.findall(text)
print(len(pics), "dn_rle pictures")

def rgb565_to_rgb(c):
    return (((c >> 11) & 31) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31)

def rgb565(r, g, b):
    return (int(r) >> 3) << 11 | (int(g) >> 2) << 5 | int(b) >> 3

def decode(w, h, rows, data):
    img = np.zeros((h, w), np.uint8)
    for sy in range(h):
        q = rows[sy]; e = rows[sy + 1]; x = 0
        while q < e and x < w:
            t = data[q]; q += 1
            if t >= 128:
                n = t - 127; c = data[q]; q += 1
                img[sy, x:x + n] = c; x += n
            else:
                n = t + 1
                for i in range(n):
                    if x >= w: break
                    b = data[q + (i >> 1)]
                    img[sy, x] = (b & 15) if i & 1 else (b >> 4); x += 1
                q += (n + 1) // 2
    return img

def kmeans(X, K, it=20):
    if len(X) <= K: return X.copy(), np.arange(len(X))
    rng = np.random.default_rng(3)
    C = X[rng.choice(len(X), K, replace=False)].astype(float)
    for _ in range(it):
        lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
        for k in range(K):
            if (lab == k).any(): C[k] = X[lab == k].mean(0)
    lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
    return C, lab

def fmt_arr(dtype, name, vals, width=32):
    out = [f"static const {dtype} {name}[{len(vals)}] = {{"]
    for i in range(0, len(vals), width):
        out.append(",".join(str(v) for v in vals[i:i + width]) + ",")
    out[-1] = out[-1][:-1] + "};"
    return "\n".join(out)

tot_old = tot_new = 0
repl = {}
for name, w, h, pal_n, rows_n, data_n in pics:
    w, h = int(w), int(h)
    pal = arrays[pal_n]; rows = arrays[rows_n]; data = arrays[data_n]
    old = len(data) + len(rows) * 2 + len(pal) * 2
    img = decode(w, h, rows, data)
    used = np.unique(img)
    trans = 0 in used
    opaque = used[used != 0]
    X = np.array([rgb565_to_rgb(pal[i]) for i in opaque])
    K = min(4 if not trans else 3, len(opaque))
    mp = {0: 0} if trans else {}
    newpal = [0]
    if len(opaque):
        C, lab = kmeans(X, K)
        for j, i in enumerate(opaque): mp[int(i)] = int(lab[j]) + 1
        newpal += [rgb565(*c) for c in C]
    newpal += [0] * (16 - len(newpal))
    lut = np.zeros(16, np.uint8)
    for a, b in mp.items(): lut[a] = b
    nimg = lut[img]
    ndata, nrows = [], [0]
    for sy in range(h):
        ndata += rle_row(nimg[sy].tolist())
        nrows.append(len(ndata))
    new = len(ndata) + len(nrows) * 2 + 32
    tot_old += old; tot_new += new
    if new < old:
        repl[pal_n] = fmt_arr("uint16_t", pal_n, newpal)
        repl[rows_n] = fmt_arr("uint16_t", rows_n, nrows)
        repl[data_n] = fmt_arr("uint8_t", data_n, ndata)
print(f"dn_rle pictures: {tot_old} -> {tot_new} bytes")

out = text
# replace from the end so offsets stay valid
for name in sorted(repl, key=lambda n: -spans[n][0]):
    s, e, dt = spans[name]
    out = out[:s] + repl[name] + out[e:]
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
open(os.path.join(HERE, "out", "art.c"), "w", encoding="utf-8").write(out)
print("wrote out/art.c", len(out), "chars (old", len(text), ")")
