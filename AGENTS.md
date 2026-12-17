# AGENTS.md

## Project

- Automata Mono is Roboto Mono (static TTFs, 2048 UPM, 10 styles) with
  JetBrains Mono's programming ligatures, box drawing, and block elements, and
  a set of glyph customizations.
- Outputs: `fonts/AutomataMono-<Style>.ttf` and the upstream OFL notices.
  Style names follow upstream; the regular italic is `Italic`.
- Cell width is 1229 units upright and 1202 italic. Read it from the font;
  never hard-code it.

## Pipeline

- `make` builds and validates; `make check` must pass after any change to
  the build. `make proof` renders before/after sheets to `build/proof/`;
  look at them after changing glyph designs. `make specimens` renders and
  compresses specimen PNGs into `docs/assets/images/` with `pngquant`.
  `make docs` compresses webfonts into `docs/assets/fonts/` with
  `woff2_compress` and builds the Zensical documentation site into `site/`
  in strict mode.
- Update the Zensical docs under `docs/` (`docs/customizations/` and
  `docs/reference/glyph_modules.md`) when adding or changing glyph
  customizations, keeping `README.md` concise.
- After any Python change, run `uv run --locked ruff format` and
  `uv run --locked ruff check`; both must be clean.
- `scripts/build_font.py` runs in FontForge's Python (`fontforge -script`):
  standard library, `fontforge`, and `psMat` only.
  `scripts/finalize.py`, `validate.py`, `proof.py`, and `specimen.py` run
  with `uv run`. `scripts/config.py` is shared and must stay
  standard-library only.
- Upstream checkouts (`RobotoMono/`, `JetBrainsMono/`) are
  fetched at commits pinned in the `Makefile`. Never modify them. Update a pin
  deliberately and rebuild from clean.
- In FontForge scripts, read curve types from a glyph's `foreground`, never
  from `font.layers`: repeated `font.layers[...]` access corrupts memory and
  segfaults later.
- `STYLES` and `JETBRAINS_WEIGHTS` appear in both the `Makefile` and
  `scripts/config.py`; keep them in sync. The Makefile must work with GNU
  Make 3.81.
- Python dependencies are managed with uv (`uv add`, `uv sync`; commands
  run with `--locked`). Keep the 7-day cooldown (`exclude-newer`) in
  `pyproject.toml`. Ask before adding Homebrew dependencies.

## Glyph customizations

- One `Customization` subclass per module in `scripts/customizations/`,
  registered in `CUSTOMIZATIONS`. Declare `redraws`, `inherits`, and
  `preserves`; the build fails on any undeclared change or unclassified
  composite. Do not weaken these checks to make a build pass.
- Derive geometry from the upstream outlines and per-style metrics (`Style`)
  so one rule covers every weight and italic. Assert the structure you rely
  on, and preserve contour direction.
- Current customizations: straight comma, its head 15% wider and raised
  with the period's top, its foot 0.74 of the head (Cyrillic tailed letters
  keep the upstream comma), i/j dots 15% larger at a 0.11 em gap and 0.009
  em left of the stem center, straight-tail y from upstream's tapered
  junction (parallel to the right edge, cut flat at the descender), t stem at
  0.86 of the way
  from x-height to cap height,   bracket arms 0.30 of the cell past the stem, parentheses as
  circular arcs cut flat at []'s top and bottom at 48 degrees, 1.04× O's stroke
  at the middle thinning to 0.80 at the cuts, curly brackets with flat vertical cuts, straight
  horizontal arms, nose, and stems at O's stroke weights, wider proportions
  (0.56 of the cell plus 0.65 of the stem), and an ink-trapped inner crotch
  aligned to [], a straight a stem cut flat at the baseline (ą follows), an @ of d's bowl
  on a straight stem at the weight of m's stems, the bowl 0.78 of the
  x-height tall and half its counter's width from the ring, which is O's
  top half and lower left quarter, straight beside the bowl, keeps
  upstream's width and top, hangs as far below the baseline as above the
  x-height, and runs flat into an upright cut under the stem, a % slash from
  the baseline to the cap height across the rings, cut flat, an r with
  i's flag and foot, its stem 0.10 of the cell left of i's, and its arm
  running flat along the stem's top into an upright cut aligned with f's
  hook, by the flat hooks' rule (ŕ ř ŗ accents move with the stem), $ and ¢
  bars through the glyph at $'s width, and a G stem cut flat at the
  baseline with a spur, joined to the bowl like d's at heights scaled by
  cap height over x-height (Ğ Ĝ Ģ Ġ and small caps follow), a Q tail at 50
  degrees, cut flat at upstream's depth and thickness with its right corner
  under the bowl's right edge (the small cap follows), a 0 with a dot in
  place of the slash: upstream's period at 0.85 of its width, at most 0.6
  of the counter's, a 1 with l's foot under the upstream flag, 6 and 9 with
  symmetric bowls drawn from o (at upstream 6's width and 0.60 of the figure
  height, centered in the figure box) and straight strokes at 60 degrees,
  tangent to the outer bowl and as thick as 7's leg, cut flat at the figure
  height and on the baseline, with 9 turned half a turn from 6 about the
  center of the figure box,
  hooks of f, g, j, and t that run flat along l's top, p's bottom, or the
  baseline into an upright cut at upstream's reach, moved along the stem
  by their overshoot (ŧ, ĳ, and dotless j follow), a period 15% larger,
  grown from the baseline (: and ; follow with their upper dots' tops
  kept; … and ‥ keep upstream's), dots of ! ? ¡ ¿ 0.9 as wide as the
  period, their strokes cut back to keep upstream's gap (‼ follows), and
  an e whose edges are c's lower ones, stretched from the bowl's bottom to
  a flat cut as wide as c's, at 0.8 of its height, with its outer corner
  at upstream's reach (ę follows; æ, œ, and ə keep upstream's).

## Ligatures

- Ligatures come from JetBrains Mono, whose diagonal strokes end in flat cuts
  like Roboto's, via `scripts/ligatures.py`. Copy decomposed outlines, never
  paste: FontForge would link components such as `::`'s colons to Roboto's
  glyphs. x is scaled to the cell and y by the ratio of the ems.
- Each style uses the JetBrains Mono weight whose operator strokes fall
  between Roboto's operators and its letter stems, or come closest (Light
  uses ExtraLight, Medium SemiBold).
- `LIGATURES` in `scripts/config.py` is the set in priority order: longest
  first, then list order where two overlap. Keep the exclusions: `&&`, `~@`,
  `\/`, `.?`, `?:`, `?=`, `?.`, `??`, `;;`, `/\`.
- Each ligature is one chaining lookup whose rule replaces the whole sequence
  with `LIG` spacers and the ligature glyph, so an overlap never leaves a
  blank spacer. Runs of its first or last character stay plain.
- `calt` is registered only under the font's own script systems, so that
  `smcp` keeps working. Italic ligatures are slanted about the math axis.
  `||` is fitted to Roboto's `|`.

## Box drawing

- U+2500–U+259F come from JetBrains Mono Regular (identical in every
  JetBrains Mono style) via `scripts/box_drawing.py`: x scaled from its cell
  to the style's cell, y from its Windows line box to Roboto's. They stay
  upright in italics. Do not redraw or adjust them.
- The only change is clamping block elements to the cell, which fixes
  JetBrains Mono's `▜`. Box drawing lines keep JetBrains Mono's 0.1 em
  overshoot so vertical lines join at line height 1.5.

## Release invariants

- With ligatures off, shaping must match Roboto Mono exactly.
- Keep these as upstream has them:
  - Vertical metrics, and the character map apart from U+2500–U+259F.
  - The table set: no GDEF, GPOS, or AAT tables.
- Every glyph has the cell advance, and every left side bearing equals the
  outline's xMin. Only box drawing lines may exceed the Windows ascent or
  descent.
- Keep upstream copyright and license notices with the fonts; do not ship
  Roboto's trademark notice.

## Working here

- Respect existing changes; never reset or revert unless asked.
- Keep comments for non-obvious reasons, not narration.
