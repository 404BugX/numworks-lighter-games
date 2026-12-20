"""Drop upgrade quotes, achievement quotes and the news texts; rebuild the text block."""
import os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "src")
DST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out_text")

data = bytearray(open(os.path.join(SRC, "data.bin"), "rb").read())
hsrc = open(os.path.join(SRC, "data.h")).read()
h = {m.group(1): int(m.group(2)) for m in re.finditer(r"#define (\w+) (-?\d+)", hsrc)}
T = h["OFF_TEXT"]; END = h["OFF_IMAGES"]

def slen(off):
    e = data.find(b"\0", T + off)
    assert e >= 0, off
    return e - (T + off) + 1

refs = []   # (abs position in file, dropped?)
def add(pos, dropped):
    refs.append((pos, dropped))

UA = 20
for i in range(h["N_ACHIEVS"]):          # name, desc, quote
    base = h["OFF_ACHIEVS"] + UA * i
    add(base + 0, False); add(base + 4, False); add(base + 8, True)
for i in range(h["N_UPGRADES"]):         # at 12: name, 16: desc, 20: quote
    base = h["OFF_UPGRADES"] + 64 * i
    add(base + 12, False); add(base + 16, False); add(base + 20, True)
for i in range(h["N_BUILDINGS"]):        # 7 texts at 16..40
    base = h["OFF_BUILDINGS"] + 56 * i
    for o in range(16, 44, 4):
        add(base + o, False)
for i in range(h["N_TIERS"]):            # name at 8
    add(h["OFF_TIERS"] + 24 * i + 8, False)
for i in range(h["N_MILKS"]):
    add(h["OFF_MILKS"] + 8 * i, False)
for i in range(h["N_NEWS"]):
    add(h["OFF_NEWS"] + 8 * i, True)

# build new text block: "" at 0, then each kept string once, in old order
kept = sorted({struct.unpack_from("<I", data, p)[0] for p, d in refs if not d} - {0})
new = bytearray(b"\0")
mapping = {0: 0}
for off in kept:
    mapping[off] = len(new)
    new += bytes(data[T + off:T + off + slen(off)])
empty = 0

# rewrite the refs in the tables (tables live before OFF_TEXT, untouched by the shift)
for p, dropped in refs:
    old = struct.unpack_from("<I", data, p)[0]
    struct.pack_into("<I", data, p, empty if dropped else mapping[old])

out = bytearray(data[:END])
out = out[:T] + new
while len(out) % 4:
    out.append(0)
images_at = len(out)
out += data[END:]
# data.h: OFF_IMAGES and DATA_SIZE
hout = hsrc
hout = re.sub(r"#define OFF_IMAGES \d+", f"#define OFF_IMAGES {images_at}", hout)
hout = re.sub(r"#define DATA_SIZE \d+", f"#define DATA_SIZE {len(out)}", hout)
os.makedirs(DST, exist_ok=True)
open(os.path.join(DST, "data.bin"), "wb").write(out)
open(os.path.join(DST, "data.h"), "w").write(hout)
print(f"text {END - T} -> {len(new)} ; data {len(data)} -> {len(out)} ; OFF_IMAGES {images_at}")
