# Validation and proofing

## Automated validation

`make check` runs [`scripts/validate.py`](../reference/validate.md) against
every compiled style in `fonts/`, comparing each font directly with upstream
Roboto Mono, the Fira Code donor weight, JetBrains Mono, and the JSON manifest
emitted by `build_font.py`.

Each style must pass six check groups:

- **Changed glyphs.** Every glyph outside the build manifest has the exact same
  decomposed outline and advance width as Roboto Mono. Every declared change
  genuinely differs, and every preserved composite stays outline-identical to
  upstream. Only `.null`, `lig.*`, `CR.*`, and the box drawing glyphs
  (`uni2500` to `uni259F`) may be added, and the character map must be
  upstream's plus U+2500–U+259F.
- **Tables and metadata.** The table set matches upstream (no `GDEF`, `GPOS`,
  or AAT tables). `OS/2`, `hhea`, `head`, `post`, and PANOSE fields match
  upstream except for intended changes, and `OS/2.ulUnicodeRange` is
  upstream's plus Box Drawing and Block Elements. Name records (including
  Fira Code's and JetBrains Mono's notices), version string, vendor ID, and
  `post.isFixedPitch == 1` are verified, and Roboto's trademark notice (name ID
  7) must be absent. Every glyph has the cell advance, every left side bearing
  equals its outline's `xMin`, and no glyph other than the Box Drawing lines
  exceeds `OS/2.usWinAscent` or `OS/2.usWinDescent`.
- **Ligature outlines.** Every retained ligature glyph's bounding box matches
  its Fira Code donor outline (within 3 font units) after Ligaturizer's em/cell
  scaling and the manifest's recorded fitting/slanting transform.
- **Box drawing outlines.** Every box drawing and block element glyph's
  bounding box (within 1 font unit) and area (within 0.5%) match JetBrains
  Mono's outline under the manifest's transform, with block elements clamped
  to the cell; the glyphs clamping changed must match the manifest. Block
  elements stay inside the cell, the full block fills it exactly, and `│`
  overshoots the line box equally at both ends, far enough to join at a line
  height of 1.5.
- **Shaping.** Tested with HarfBuzz across eight script/language combinations
  (auto, `Latn`, `Cyrl`, `Grek`, `Latn/ca`, `Latn/ro`, `Latn/tr`, `Cyrl/sr`)
  and with CoreText on macOS:
  - Every retained ligature forms using spacer (`CR.*`) and ligature (`lig.*`)
    glyphs while keeping one cell advance per input character.
  - Every ligature still forms between box drawing characters (`│->┆`).
  - Every box drawing and block element character shapes to its own glyph in
    one cell, with and without `calt`.
  - Every excluded ligature stays unligated.
  - `calt=0` disables every ligature.
  - `smcp=1` produces small capitals (`A.smcp`, `I.smcp`) in every system.
  - Printable ASCII renders without `.notdef` and with exact cell advances.
- **Upstream parity.** With `calt=0`, every mapped Unicode character (`>= U+0020`)
  and a set of combining, Vietnamese, Cyrillic, and code sample strings shape
  identically to Roboto Mono, both normally and with `smcp=1`.

To validate a single style:

```sh
uv run --locked python scripts/validate.py --style Regular
```

## Proof sheets

`make proof` runs [`scripts/proof.py`](../reference/proof.md), shaping text
with HarfBuzz and rasterizing it with FreeType into PNG comparison sheets under
`build/proof/`:

- **`glyphs.png`** - all redrawn glyphs and key composites in every style at
  72 px, with Roboto Mono above Automata Mono.
- **`small-sizes.png`** - code samples in Regular and Bold at 11, 12, 13, 14,
  and 16 px, both unhinted (as on macOS) and hinted (as on Windows and Linux),
  magnified 3x with nearest-neighbor scaling.
- **`ligatures.png`** - retained and excluded ligature sequences in every style
  at 40 px, with `calt` on and off.
- **`box-drawing.png`** - tables, boxes, trees, block elements, and shades in
  every style at 32 px, set solid and at a line height of 1.5, where vertical
  lines must still join.

Always inspect the proof sheets after changing any glyph customization.
