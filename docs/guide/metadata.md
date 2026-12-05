# Metadata and release invariants

Automata Mono keeps Roboto Mono's metrics and layout structure intact, and its
character coverage apart from the added [box drawing](box-drawing.md) blocks,
while fixing metadata and regenerating hinting for the modified outlines.

## Metadata changes

- **Names.** Fonts are named **Automata Mono**, following Roboto Mono's Google
  Fonts naming scheme: Regular, Italic, Bold, and Bold Italic form the legacy
  four-style family (name IDs 1, 2, 4, 6), while Thin, Light, and Medium also
  set typographic family/subfamily records (name IDs 16 and 17).
  - Roboto Mono's trademark notice (name ID 7) is dropped.
  - Fira Code's and JetBrains Mono's copyright notices are appended to Roboto
    Mono's copyright record (name ID 0).
  - The version string (name ID 5) records the Automata Mono version alongside
    the upstream Roboto Mono, Fira Code, and JetBrains Mono revisions.
  - Name records use Windows English (`platformID=3, platEncID=1, langID=0x409`)
    only; legacy Mac `cmap` subtables added by FontForge are removed.
- **Monospace flag.** `post.isFixedPitch` is set to `1`. Upstream leaves this
  unset even though every glyph shares a single cell advance.
- **Unicode ranges.** `OS/2.ulUnicodeRange` adds bits 43 (Box Drawing) and 44
  (Block Elements) to upstream's.
- **Bounding box.** Box drawing lines run 0.1 em past the line box, so the
  `head` bounding box grows from upstream's line box (−555 to 2146) to −760
  to 2351. Line spacing still comes from the unchanged `hhea` and `OS/2`
  metrics.
- **Hinting.** Old TrueType instructions (`cvt `, `fpgm`, `prep`, `gasp`) are
  dropped before finalization and regenerated fresh with `ttfautohint`.

## Release invariants

Every compiled font is verified against these invariants by
[`scripts/validate.py`](../development/validation.md):

- **Upstream shaping parity.** With `calt` disabled (`calt=0`), every mapped
  character and test string shapes identically to Roboto Mono, both normally
  and with `smcp=1`.
- **Vertical metrics and character map.** `OS/2` (apart from the added Unicode
  range bits), `hhea`, `head` (apart from the bounding box), and `post` metrics
  (including italic caret slope and underline position/thickness, which
  FontForge alters on export) and PANOSE match upstream. The Unicode `cmap` is upstream's plus U+2500–U+259F;
  the build stops if upstream gains any of those characters.
- **Table set.** Identical to upstream Roboto Mono: no `GDEF`, `GPOS`, or AAT
  tables. Synthesized `GPOS` and `GDEF` tables written by FontForge are checked
  for unexpected content and removed so HarfBuzz continues deriving mark
  classes from Unicode.
- **Advance width and side bearings.** Every glyph (including FontForge's empty
  `.null` glyph) has the exact cell advance, every non-empty glyph's left side
  bearing equals its outline's `xMin`, and no outline exceeds `OS/2.usWinAscent`
  or `OS/2.usWinDescent` except Box Drawing lines, which overshoot the line box
  by design and are checked against JetBrains Mono instead.
- **Box drawing.** Every box drawing and block element outline is JetBrains
  Mono's under the recorded fit, block elements stay inside the cell, and
  vertical lines join at a line height of 1.5.
- **Licensing.** Upstream copyright and OFL notices (`OFL-Roboto-Mono.txt`,
  `OFL-Fira-Code.txt`, and `OFL-JetBrains-Mono.txt`) ship alongside the
  compiled TTFs in `fonts/`.
