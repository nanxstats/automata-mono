# Metadata and release invariants

Automata Mono keeps Roboto Mono's metrics, character coverage, and layout
structure intact while fixing metadata and regenerating hinting for the
modified outlines.

## Metadata changes

- **Names.** Fonts are named **Automata Mono**, following Roboto Mono's Google
  Fonts naming scheme: Regular, Italic, Bold, and Bold Italic form the legacy
  four-style family (name IDs 1, 2, 4, 6), while Thin, Light, and Medium also
  set typographic family/subfamily records (name IDs 16 and 17).
  - Roboto Mono's trademark notice (name ID 7) is dropped.
  - Fira Code's copyright notice is appended to Roboto Mono's copyright record
    (name ID 0).
  - The version string (name ID 5) records the Automata Mono version alongside
    the upstream Roboto Mono and Fira Code revisions.
  - Name records use Windows English (`platformID=3, platEncID=1, langID=0x409`)
    only; legacy Mac `cmap` subtables added by FontForge are removed.
- **Monospace flag.** `post.isFixedPitch` is set to `1`. Upstream leaves this
  unset even though every glyph shares a single cell advance.
- **Hinting.** Old TrueType instructions (`cvt `, `fpgm`, `prep`, `gasp`) are
  dropped before finalization and regenerated fresh with `ttfautohint`.

## Release invariants

Every compiled font is verified against these invariants by
[`scripts/validate.py`](../development/validation.md):

- **Upstream shaping parity.** With `calt` disabled (`calt=0`), every mapped
  character and test string shapes identically to Roboto Mono, both normally
  and with `smcp=1`.
- **Vertical metrics and character map.** `OS/2`, `hhea`, `head`, `post`
  metrics (including italic caret slope and underline position/thickness, which
  FontForge alters on export), PANOSE, and the Unicode `cmap` match upstream.
- **Table set.** Identical to upstream Roboto Mono: no `GDEF`, `GPOS`, or AAT
  tables. Synthesized `GPOS` and `GDEF` tables written by FontForge are checked
  for unexpected content and removed so HarfBuzz continues deriving mark
  classes from Unicode.
- **Advance width and side bearings.** Every glyph (including FontForge's empty
  `.null` glyph) has the exact cell advance, every non-empty glyph's left side
  bearing equals its outline's `xMin`, and no outline exceeds `OS/2.usWinAscent`
  or `OS/2.usWinDescent`.
- **Licensing.** Upstream copyright and OFL notices (`OFL-Roboto-Mono.txt` and
  `OFL-Fira-Code.txt`) ship alongside the compiled TTFs in `fonts/`.
