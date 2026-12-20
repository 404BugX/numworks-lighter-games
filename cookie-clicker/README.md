# Cookie Clicker, lighter — a NumWorks build

**`CookieClickerLite.nwa`: 1 306 828 → 646 888 bytes (−50.5 %).**

Cookie Clicker on the NumWorks calculator, keeping the game identical while taking
half the space of the original port.

|                                  | upstream | this build |
|----------------------------------|---------:|-----------:|
| `data.bin`                        | 1 024 484 B | 364 528 B |
| `CookieClickerLite.nwa`           | 1 306 828 B | **646 888 B** |
| linked image (`nwa-bin --ram-length 133652`) | 1 185 544 B | 525 664 B |

Ready to install: [`dist/CookieClickerLite.nwa`](dist/CookieClickerLite.nwa)
(the app is named **Cookie Clicker Lite** in the calculator's menu)

Before / after (same moment in a fresh bakery, emulator screenshot):

![before](media/before.png)
![after](media/after.png)

## What changed

1. **Pictures in 2 bits (4 colours).** Every one of the 1 556 pictures is quantized
   to at most 4 colours — its own palette (peaked as RGB565 + alpha) — and stored in
   a new **P2** format (2 bits per pixel). `src/gfx.c` got the 2-bit path (`index_at`,
   `row`, `unpack`), `tools/pictures.py` writes and reads it. The picture data went
   from 639 KB to 133 KB.
2. **No flavour text.** Removed the upgrade quotes (102 KB), the news ticker lines
   (41 KB) and the achievement quotes (4 KB): 147 KB of strings, the text block is
   227 KB → 81 KB. Numbers, effect descriptions, names and all tables are untouched.
3. **Procedural backgrounds.** The big full-screen pictures are drawn by code
   instead of being stored: the blue tiled wall, the falling cookies (3 densities),
   the ascension screen's stars, and the glow behind the cookie (white / gold / red).
   Their pixels were removed from `data.bin`.
4. **The big cookie** is quantized to 3 colours (chips, dough, light) so it keeps its
   look instead of turning into a flat disc.

Everything else is the upstream game: same gameplay, same numbers, same fonts.

## Build

Needs `arm-none-eabi-gcc` (with newlib) on the PATH (`TOOLCHAIN=` also works) and
Node for `nwlink`:

    cd games/cookieclicker
    make build            # -> output/cookieclicker.nwa

Rebuild `src/data.bin` from the original one (`opt/original/data.*`, as shipped upstream):

    cd games/cookieclicker
    cp opt/original/data.* src/
    python3 opt/quantize_relayout.py        # -> opt/out/  (4-colour pictures, cookie, blanks)
    python3 opt/drop_texts.py opt/out opt/out2
    cp opt/out2/data.* src/
    make build

`quantize_relayout.py` needs Python 3 with NumPy and Pillow.

## Credits and license

Based on **Cookie Clicker**, the NumPlay game written in C by Mason Chen
(`games/cookieclicker` in Mason363/NumPlay), which is GPL-3.0.
Cookie Clicker is by **Orteil** (DashNet) and Opti; the game's numbers, texts and
pictures are its own (version 2.058). Not affiliated with Orteil or DashNet.

This repository is licensed under the GNU GPL v3, see [LICENSE](LICENSE) — the
fonts' licenses are in [LICENSES](LICENSES/).
