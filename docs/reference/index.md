# API reference

The build and verification scripts live under `scripts/` and run in two Python
environments:

- **FontForge Python** (`fontforge -lang=py -script`) runs `build_font`,
  `ligatures`, `box_drawing`, and `customizations.*`.
- **uv Python** (`uv run --locked python`) runs `finalize`, `validate`,
  `proof`, and `specimen`.
- **`config`** is shared by both and uses the standard library only.

| Module | Runtime | Purpose |
| --- | --- | --- |
| [`config`](config.md) | Shared (stdlib) | Family metadata, style names, upstream and JetBrains Mono paths, the ligature set and donor weights |
| [`build_font`](build_font.md) | FontForge | Per-style FontForge driver applying glyph customizations, ligatures, and box drawing |
| [`ligatures`](ligatures.md) | FontForge | JetBrains Mono ligatures fitted to the cell, italic slanting, `\|\|` fitting, `calt` lookups |
| [`box_drawing`](box_drawing.md) | FontForge | JetBrains Mono box drawing and block elements, fitted to the cell |
| [`finalize`](finalize.md) | uv | fontTools post-processing: layout cleanup, `.null` width, side bearings, metadata |
| [`validate`](validate.md) | uv | Table, metadata, outline, box drawing, and HarfBuzz/CoreText shaping verification |
| [`proof`](proof.md) | uv | Before/after PNG proof sheet renderer (HarfBuzz + FreeType) |
| [`specimen`](specimen.md) | uv | Marketing specimen poster renderer (HarfBuzz + FreeType + Pillow) |
| [`customizations`](customizations.md) | FontForge | `Customization` contract, `Style` metrics, enforcement driver, outline and geometry helpers |
| [`customizations.*`](glyph_modules.md) | FontForge | Individual glyph customization subclasses in pipeline order |

