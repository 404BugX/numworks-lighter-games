"""Hill Climb Racing pictures -> 4 colours, 2 bits a pixel (IMG_P2)."""
import os, sys, struct, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
data = open(os.path.join(SRC, "data.bin"), "rb").read()
nimg, nfont = struct.unpack_from("<II", data, 4)
offs = struct.unpack_from("<%dI" % (nimg + nfont), data, 16)
blobs = [data[offs[i]:(offs[i + 1] if i + 1 < len(offs) else len(data))] for i in range(nimg + nfont)]
fonts = blobs[nimg:]

IMG_OPAQUE, IMG_CROPPED, IMG_TILED, IMG_P2 = 1, 2, 4, 8

def kmeans(X, K, it=20, seed=0):
    if len(X) <= K:
        return X.copy(), np.arange(len(X))
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), K, replace=False)].astype(np.float64)
    for _ in range(it):
        lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
        for k in range(K):
            if (lab == k).any():
                C[k] = X[lab == k].mean(0)
    lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
    return C, lab

def quant_pic(blob, idx_pic):
    w, h, n, flags, ppm4, px4, py4, clear = struct.unpack_from("<HHHHHhhH", blob, 0)
    if flags & IMG_TILED:
        return blob, False
    p = 16
    rgba = np.frombuffer(blob, np.uint8, 4 * n, p).reshape(n, 4).astype(np.int64)
    p += 4 * n
    if flags & IMG_OPAQUE:
        p += 2 * n
    if flags & IMG_CROPPED:
        x0, y0, cw, ch = struct.unpack_from("<BBBB", blob, p)
        p += 4
    else:
        cw, ch = w, h
    px = np.frombuffer(blob, np.uint8, cw * ch, p).reshape(ch, cw)
    # straight RGBA of the used colours
    used, counts = np.unique(px, return_counts=True)
    straight = np.zeros((n, 4), np.float64)
    for i in range(n):
        R, G, B, A = rgba[i]
        if A > 0:
            straight[i] = [min(255, R * 255 / A), min(255, G * 255 / A), min(255, B * 255 / A), A]
    # alpha is a hard mask (alpha < 96 -> fully transparent), and only the RGB of the opaque pixels is quantized
    a_used = straight[used][:, 3]
    trans = used[a_used < 96]
    opaque = used[a_used >= 96]
    cols_new = []
    mp = np.zeros(256, np.uint8)
    if len(trans):
        mp[trans] = 0
        cols_new.append(np.array([0.0, 0.0, 0.0, 0.0]))
        base = 1
    else:
        base = 0
    if len(opaque):
        K = min(4 - base, len(opaque))
        C, lab = kmeans(straight[opaque][:, :3], K, seed=1)
        mp[opaque] = lab + base
        cols_new += [np.array([c[0], c[1], c[2], 255.0]) for c in C]
    ncol = len(cols_new)
    newpx = mp[px]
    pal = np.zeros((ncol, 4), np.uint8)
    for k, v in enumerate(cols_new):
        r, g, b, a = v
        a = int(round(max(0, min(255, a))))
        if flags & IMG_OPAQUE:
            a = 255
        pal[k] = [int(r * a // 255 + 0.5), int(g * a // 255 + 0.5), int(b * a // 255 + 0.5), a]
    clear_new = int(mp[clear]) if (flags & IMG_CROPPED) else 0
    C = cols_new
    out = bytearray(struct.pack("<HHHHHhhH", w, h, ncol, flags | IMG_P2, ppm4, px4, py4, clear_new))
    out += pal.tobytes()
    if flags & IMG_OPAQUE:
        for k in range(ncol):
            r, g, b, a = C[k]
            v = (((int(r) >> 3) << 11) | ((int(g) >> 2) << 5) | (int(b) >> 3))
            out += struct.pack("<H", v)
    if flags & IMG_CROPPED:
        out += bytes((x0, y0, cw, ch))
    # 2-bit rows, padded to a byte
    stride = (cw + 3) // 4
    packed = np.zeros((ch, stride), np.uint8)
    for s in range(4):
        cols = newpx[:, s::4]
        sh = 6 - 2 * s
        packed[:, :cols.shape[1]] |= (cols.astype(np.uint8) << sh)
    out += packed.tobytes()
    out += bytes(-len(out) % 4)
    return bytes(out), True

# HUD / small UI pictures kept as they are (4 colours made the gauges, pedals and icons rough)
KEEP = {"COIN_ICON", "FUEL_ICON", "FUEL_LOW", "METER_RPM", "METER_BOOST", "NEEDLE", "PEDAL_GAS", "PEDAL_GAS_DOWN",
        "PEDAL_BRAKE", "PEDAL_BRAKE_DOWN", "UP_ENGINE", "UP_TIRES", "UP_AIR", "UP_DOWNFORCE", "COIN5", "COIN25",
        "COIN100", "COIN500", "FUELCAN", "LOCK", "START"}

newblobs = []
tot_before = tot_after = 0
names = re.findall(r"IMG_(\w+),", open(os.path.join(SRC, "data.h")).read())
for i in range(nimg):
    if i < len(names) and names[i] in KEEP:
        newblobs.append(blobs[i]); tot_before += len(blobs[i]); tot_after += len(blobs[i]); continue
    nb, q = quant_pic(blobs[i], i)
    newblobs.append(nb)
    tot_before += len(blobs[i]); tot_after += len(nb)
newall = newblobs + list(fonts)
head = 16 + 4 * len(newall)
offs2, at = [], head
for b in newall:
    offs2.append(at); at += len(b)
out = bytearray(b"HCRD" + struct.pack("<III", nimg, nfont, 0))
out += b"".join(struct.pack("<I", o) for o in offs2)
for b in newall:
    out += b
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
open(os.path.join(HERE, "out", "data.bin"), "wb").write(out)
print(f"pictures {tot_before} -> {tot_after} ; data.bin {len(data)} -> {len(out)}")
