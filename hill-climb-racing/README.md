# Hill Climb Racing, lighter — a NumWorks build

**`HillClimbRacingLite.nwa`: 1 439 004 → 687 564 bytes (−52.2 %).**

Hill Climb Racing on the NumWorks calculator: the same game, its pictures stored in
2 bits and its palettes trimmed.

| | upstream | this build |
|---|---:|---:|
| `src/data.bin` | 1 178 884 B | 427 440 B |
| `HillClimbRacingLite.nwa` | 1 439 004 B | **687 564 B** |

Ready to install: [`dist/HillClimbRacingLite.nwa`](dist/HillClimbRacingLite.nwa)
(the app is named **Hill Climb Lite** in the calculator's menu)

Before / after (same stage, same moment; emulator screenshots):

![before](media/before.png)
![after](media/after.png)

## What changed

1. **Pictures in 4 colours, 2 bits per pixel.** All 160 pictures — the 128 plain
   ones (sprites, vehicles, grounds, skies, moon/planet…) and the 32 tiled menu ones
   (logo, vehicle and stage thumbnails, upgrade icons…) — are quantized to at most
   4 colours with `k-means` on RGB, alpha used as a hard mask (alpha < 96 is fully
   transparent, so no halos or stray pixels in the holes). Each picture keeps its
   own palette and its pixel indices are packed 4 to a byte. A new flag `IMG_P2`
   tells the drawing code to read them so; `src/gfx.c` got the 2-bit path in
   `paint_blit`, `paint_blit_cropped`, `paint_image` / `paint_image_cropped`
   (scaled and turned), `paint_ground` and `paint_liquid`, and `src/run.c` in
   `make_sky` (the tiled pictures simply become plain 2-bit ones).
   Picture bytes: 1 050 792 → 299 348; the palettes went from 98 KB to about 3 KB.
2. **HUD widgets left as they were.** The gauges, needle, pedals, coin and fuel
   icons, the four upgrade icons, the locked/start badges and the in-world coins and
   fuel can keep all their colours (they are small, and 4 colours made them rough).
3. **Untouched:** the four fonts (127 KB), the gameplay code and its numbers.

Everything else is the upstream game: same physics (Box2D 2.2.1), same stages,
vehicles, prices and saves.

## Build

Needs `arm-none-eabi-gcc` (with newlib), `arm-none-eabi-g++` and Node for `nwlink`:

    cd games/hillclimb
    make build            # -> output/hillclimb.nwa

Rebuild `src/data.bin` from the original one (`opt/original/data.*`, as shipped
upstream):

    cd games/hillclimb
    cp opt/original/data.* src/
    python3 opt/quantize_hc.py          # -> opt/out/data.bin
    cp opt/out/data.bin src/
    make build

`quantize_hc.py` needs Python 3 with NumPy.

## Credits and license

Based on the **Hill Climb Racing** NumPlay game by Mason Chen (`games/hillclimb` in
`Mason363/NumPlay`), GPL-3.0. Hill Climb Racing is by **Fingersoft** (2012); its
pictures, numbers and rules are the game's own. The physics is **Box2D 2.2.1** by
Erin Catto (zlib license, `games/hillclimb/src/box2d/License.txt`), the text is set
in **Teko** (SIL OFL, see `LICENSES/OFL-1.1-Teko.txt`). Not affiliated with Fingersoft.

This repository is licensed under the GNU GPL v3, see [LICENSE](../../LICENSE).
