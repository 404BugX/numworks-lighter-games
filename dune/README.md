# Dune, lighter — a NumWorks build

**`DuneLite.nwa`: 397 252 → 305 776 bytes (−23.0 %).**

Dune on the NumWorks calculator: the same game, its pictures stored in 4 colours
instead of 16 and re-run-length-encoded.

| | upstream | this build |
|---|---:|---:|
| `dn_rle` pictures (pixels, runs, palettes) | 223 559 B | 132 086 B |
| `DuneLite.nwa` (our build, same toolchain) | 397 252 B | **305 776 B** |

Ready to install: [`dist/DuneLite.nwa`](dist/DuneLite.nwa)
(the app is named **Dune Lite** in the calculator's menu)

Before / after (same moment on the first dune; emulator screenshots):

![before](media/before.png)
![after](media/after.png)

## What changed

1. **53 run-length pictures quantized to 4 colours.** Each one is decoded, its
   colours (up to 16) reduced with k-means to at most 3 opaque colours (index 0
   stays the transparent one), then re-encoded row by row with the game's own RLE
   (`tools/data.py: rle_row`). Fewer colours means much longer runs, which is where
   the bytes go: 223 559 → 132 086 bytes for these pictures.
2. **Palettes trimmed** to the colours actually used (stored in the same 16-entry
   table, zeros after).
3. **Untouched:** the `dn_raw` sprites (18 KB), the coverage masks, the Bango Pro
   font, the physics and the gameplay code.

The visible effect is the same as the other lighter games: gradients band a
little (16 → 4 colours), the game plays exactly the same.

## Build

Needs `arm-none-eabi-gcc` (with newlib) and Node for `nwlink`:

    cd games/dune
    make build            # -> output/dune.nwa

Rebuild `src/art.c` from the original one (`opt/original/art.c`, as shipped upstream):

    cd games/dune
    cp opt/original/art.c src/art.c
    python3 opt/quantize_dune.py        # -> opt/out/art.c
    cp opt/out/art.c src/art.c
    make build

`quantize_dune.py` needs Python 3 with NumPy and Pillow.

## Credits and license

Based on **Dune** for NumPlay, adapted by **Bobydeluxe**. Inspired by **Dune!** by
Team Lava (not affiliated). The pictures, the Bango Pro lettering and the texts come
from **Dune Rider** (Inlogic Software's web version). The ball moves as in **p2.js
0.7.1** by Stefan Hedman (MIT license). The game's code is GPL-3.0, see
[LICENSE](../../LICENSE).
