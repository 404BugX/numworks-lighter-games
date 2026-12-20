# NumWorks Lighter Games

NumWorks calculator games, **made smaller** — same gameplay, lighter data.

| Game | Size before → after |
|---|---|
| **Cookie Clicker Lite** | 1 306 828 → 646 888 bytes (**−50.5 %**) |
| **Hill Climb Racing Lite** | 1 439 004 → 687 564 bytes (**−52.2 %**) |
| **Dune Lite** | 397 252 → 305 776 bytes (**−23.0 %**) |

One folder per game. Each has its own `README.md`, its buildable source (the
modified game plus the parts of NumPlay it needs), screenshots, and a ready-to-install
`.nwa` in `dist/`. The Releases page carries the built files (tag `v1.0`).

## How the games are made lighter

Every game keeps its original gameplay code and tables; the weight is almost always
in the pictures, the strings and the fonts. The levers, in order of return:

1. **Pictures to 4 colours, 2 bits per pixel** (biggest win). Each picture keeps its
   own small palette, and the pixel indices are packed 4 to a byte in `data.bin`.
   The drawing code gets a 2-bit path (`IMG_P2`). Images that are pure UI/HUD widgets
   (gauges, pedals, coin icons…) are left untouched when 4 colours would make them
   rough.
2. **Palettes trimmed.** Palettes of 200+ RGBA + RGB565 entries become 4 entries.
3. **Flavour text removed** when it has no effect on play (quotes, news ticker…);
   numbers, effect descriptions and names stay.
4. **Procedural backgrounds** for the big full-screen pictures (walls, skies, stars,
   the glow behind the cookie): drawn by a few lines of code instead of stored.
5. Fonts and gameplay tables are kept as they are, and the code is only touched to
   read the lighter formats.

The apps are named **... Lite** in the calculator's menu, so they stand next to the originals.

We try to stay as faithful as possible. The compression can be felt a little on the
pictures (fewer shades, softer edges after quantization), but it never affects how
the games play: controls, physics, numbers, saves and screens are the same.

## Folder layout

```
cookie-clicker/        Cookie Clicker (NumPlay port by Mason Chen)
  README.md  dist/  media/  games/  platform/  tools/
hill-climb-racing/     Hill Climb Racing (NumPlay port by Mason Chen)
  README.md  dist/  media/  games/  platform/  launcher/  tools/
dune/                  Dune (NumPlay game adapted by Bobydeluxe)
  README.md  dist/  media/  games/  platform/  launcher/  tools/
```

Each folder builds on its own: `cd <game>/games/<name> && make build`
(`arm-none-eabi-gcc` + Node `nwlink`, as upstream).

## License and credits

GPL-3.0, see [LICENSE](LICENSE) and the fonts' licenses in [LICENSES](LICENSES/).

The games come from NumPlay (GPL-3.0): Cookie Clicker and Hill Climb Racing are written
in C by **Mason Chen** (`Mason363/NumPlay`), Dune is adapted by **Bobydeluxe**. **Cookie Clicker** is by Orteil (DashNet); **Hill Climb Racing** is by
Fingersoft (its physics uses Box2D 2.2.1, zlib license). These are unofficial fan
builds, not affiliated with the original authors.
