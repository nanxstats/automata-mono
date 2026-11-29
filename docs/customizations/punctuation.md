# Punctuation and symbols

## Period, colon, semicolon, !, ?, ¡, and ¿ { #larger-dots }

**Module:** [`customizations.punctuation_dots`](../reference/glyph_modules.md#customizations.punctuation_dots)
(`LargerDots`) · **Redraws:** `period`, `exclam`, `question`, `exclamdown`, `questiondown`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>. : ; ! ? ¡ ¿ ‼  … ‥</span>
    <span class="specimen-italic">. : ; ! ? ¡ ¿ ‼  … ‥</span>
  </div>
</div>

Roboto's period is small for its stems: 1.58 times as wide as the stem of `n`
in Regular, against 1.79 to 1.98 in JetBrains Mono, IBM Plex Mono, Source Code
Pro, DM Mono, and Google Sans Code. The dots of `!` and `?` are smaller still,
0.79 (Regular) to 0.84 (Light and Bold) as wide as the period (0.97 in Thin),
where those fonts draw them 0.86 to 1.00 as wide from Light to Bold.

- **Period.** 15% larger, matching the scaling of `i` and `j` dots, so it keeps
  Roboto's progression across weights. It grows from the middle of its bottom,
  staying on the baseline. In Regular it is now 164 units per 1000 em wide—as
  in JetBrains Mono (164) and Google Sans Code (164.5)—and 1.82 times the stem.
  In Bold it is 1.59 times the stem (1.36 to 1.58 in those fonts).
- **Colon and semicolon.** Both use the period. The lower dot of `:` grows up
  from the baseline, and the upper dots of `:` and `;` grow down from their
  tops, so both glyphs keep their height.
- **`!` `?` `¡` `¿`.** Their dots are 0.9 as wide as the larger period, as in
  JetBrains Mono and Source Code Pro (0.86 to 0.91 from Regular to Bold): 31%
  larger than Roboto's in Regular and 23% in Bold. Each dot keeps its own
  shape, its center, and its place on the baseline (on top in `¡` and `¿`). The
  stroke is cut back by as much as the dot grows, keeping Roboto's gap. In
  Bold, `?`'s dot would otherwise come within 37 units per 1000 em of the
  stroke; cutting back leaves `?` a short stub in Bold, as in IBM Plex Mono and
  Source Code Pro. `‼` follows.

`…` and `‥` keep Roboto's dots: the reference fonts draw them smaller than
their periods, and larger dots would nearly touch. The dot of `0` remains
upstream Roboto's period, scaled down.

---

## Comma and semicolon { #straight-comma }

**Module:** [`customizations.comma`](../reference/glyph_modules.md#customizations.comma)
(`StraightComma`) · **Redraws:** `comma`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>, ; . :  Ҋ ҋ Ӆ ӆ Ӊ ӊ Ӎ ӎ</span>
    <span class="specimen-italic">, ; . :  Ҋ ҋ Ӆ ӆ Ӊ ӊ Ӎ ӎ</span>
  </div>
</div>

Replaces Roboto's flat head and curved hook with a straight, tapered stroke in
the style of JetBrains Mono.

It keeps the center of Roboto's head and its depth in each weight, so the comma
still scales with the stem and the semicolon stays aligned under its dot. The
tail leans about 10 degrees, as in JetBrains Mono.

The head grows with the period (see [larger dots](#larger-dots)): it is 15%
wider, keeping Roboto's 0.69 of the period's width in Regular (JetBrains Mono
0.66, DM Mono 0.74), and its top rises as far as the period's. The foot keeps
its width, so it is 0.74 as wide as the head, as in DM Mono (0.72 to 0.76;
JetBrains Mono's is about 0.85).

`;` inherits the new comma. The Cyrillic letters with a tail (`Ҋ` `ҋ` `Ӆ` `ӆ`
`Ӊ` `ӊ` `Ӎ` `ӎ`) reuse the comma for their descenders and are decomposed to
keep Roboto's design.

---

## Brackets { #longer-brackets }

**Module:** [`customizations.brackets`](../reference/glyph_modules.md#customizations.brackets)
(`LongerBrackets`) · **Redraws:** `bracketleft`, `bracketright`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>[ ] | l  a[i] [0]</span>
    <span class="specimen-italic">[ ] | l  a[i] [0]</span>
  </div>
</div>

Short arms make `[` and `]` hard to tell from `|` and `l` at small sizes, and
Roboto's arms shorten further in heavier weights (0.18 of the cell past the
stem in Regular, down to 0.14 in Bold), where they get stubby.

The arms now extend 0.30 of the cell past the stem in every weight: 369 units
upright. That is two-thirds longer than before in Regular and more than twice
as long in Bold, sitting between JetBrains Mono (about 0.26) and IBM Plex Mono
and Source Code Pro (about 0.35). The stem, arm thickness, and height are
unchanged, and italic arm tips keep their slant.

---

## Percent { #full-percent-slash }

**Module:** [`customizations.percent`](../reference/glyph_modules.md#customizations.percent)
(`FullPercentSlash`) · **Redraws:** `percent`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>% / ‰  100%</span>
    <span class="specimen-italic">% / ‰  100%</span>
  </div>
</div>

Roboto's slash covers only the middle three-quarters of the cap height, and its
ends are cut square to the stroke. The slash now runs from the baseline at the
left edge of the upper ring to the cap height at the right edge of the lower
ring, with flat ends like `/`, as in JetBrains Mono.

It leans at about 55 degrees instead of 61 (also as in JetBrains Mono) and
keeps its thickness, so it sits 5% to 35% farther from the rings than before.
The rings are unchanged. Italics slant the upright design, as JetBrains Mono
does; their slash ends reach 66 to 116 units past the cell, closer to
neighboring glyphs than upstream but within the spacing of Roboto's own
tightest italic pairs. `‰` keeps Roboto's design.

---

## Dollar and cent { #full-currency-bars }

**Module:** [`customizations.currency_bars`](../reference/glyph_modules.md#customizations.currency_bars)
(`FullCurrencyBars`) · **Redraws:** `dollar`, `cent`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>$ ¢  $HOME ${value} $100.00</span>
    <span class="specimen-italic">$ ¢  $HOME ${value} $100.00</span>
  </div>
</div>

Roboto's bar ends stick out above and below the outline but stop at it. The bar
now runs straight through from top to bottom, as in JetBrains Mono, IBM Plex
Mono, and DM Mono, closing the two counters of `$` and the left of the counter
of `¢`:

- **Position.** Upstream draws the two ends of `$`'s bar up to 21 units apart
  in upright styles and up to 49 in italics, varying by weight. The bar runs
  halfway between them, upright or at the italic angle.
- **Width.** `$` keeps the width of its bar ends, 0.81 of the stem of `n` in
  Regular. The reference fonts draw both bars at the same width, 0.50 to 0.83
  of their stems. Roboto's `¢` ends are as wide as the stroke of `c`, which
  would clog the counter, so `¢` takes `$`'s bar width: 149 units instead of
  185 in Regular, and 160 instead of 200 in Bold.

---

## At sign { #upright-at }

**Module:** [`customizations.at_bowl`](../reference/glyph_modules.md#customizations.at_bowl)
(`UprightAt`) · **Redraws:** `at`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>a @ d O  name@mail.com @Override</span>
    <span class="specimen-italic">a @ d O  name@mail.com @Override</span>
  </div>
</div>

Roboto draws `@` around a single-story `a` of its own, slanted even in upright
styles, whose tail curls out into a ring that sits on the baseline. Next to
Automata Mono's upright `a`, it reads as a different letter in email addresses
and decorators. JetBrains Mono, DM Mono, Google Sans Code, and Source Code Pro
stand an upright bowl on a straight stem that ends like their `a`'s and rises
into the ring as its right side. Their rings hang below the baseline, so the
bowl lines up with the lowercase around it. Automata Mono's `@` now does the
same:

- **Placement.** The ring keeps Roboto's width and top, at about the cap
  height, and hangs as far below the baseline as it rises above the x-height:
  376 units in Regular, 0.35 of the x-height, as JetBrains Mono's does (0.33).
  So it is centered on the lowercase. In italics, it moves right by half its
  drop times the slant (33 units in Italic), so the slanted glyph stays
  centered where Roboto's was. It then reaches up to 39 units past the cell on
  the right and 18 on the left, within the overhangs of Roboto's own italics:
  `f`, `T`, and `W` reach 36 to 113 units past the right, and `m` 32 past the
  left in Bold Italic.
- **Bowl.** `d`'s bowl, round where its top and bottom meet the stem, which
  stands on a flat foot like `a`'s and `d`'s. JetBrains Mono, DM Mono, and
  Google Sans Code draw their `a`s with flat-topped bowls, as Roboto does, but
  round the bowls of their `@`s. The bowl is 0.78 of the x-height tall, as
  JetBrains Mono's is in every weight (Google Sans Code's 0.73, DM Mono's
  0.69, and IBM Plex Mono's 0.66), and centered on the lowercase. That leaves
  0.31 of the x-height above and below it in Regular and 0.25 in Bold, against
  JetBrains Mono's 0.29 to 0.31 and 0.26. `d`'s bowl is fitted to it at 0.75
  of its height and 0.72 (Bold Italic) to 0.90 (Thin) of its width.
- **Weight.** `@` crosses the cell three times, as `m` does, so the stem and
  the ring's sides are as thick as `m`'s stems: 176 units in Regular, 0.95 of
  `d`'s stem, and 0.90 of it in Bold. JetBrains Mono's `@` is within 4% of its
  `m`'s stems from Thin to Bold, and IBM Plex Mono's and Google Sans Code's
  are 0.84 to 0.99 of theirs. `d`'s and `O`'s other strokes thin by the same
  fraction. Roboto's ring is 0.66 of the stem in Regular, and its hyphen 0.82,
  lighter than the letters around `@`.
- **Ring.** Above the bowl, the ring is `O`'s top half, one curve over the top
  inside and out, 0.44 to 0.47 of the x-height tall. Its sides run straight
  beside the bowl, from its bottom to its top, as JetBrains Mono's do. Below,
  it is `O`'s lower left quarter, which runs flat into an upright cut under
  the stem's inner edge, as in IBM Plex Mono. JetBrains Mono and DM Mono also
  cut theirs upright, JetBrains Mono's 0.08 of the cell short of the stem's
  inner edge and DM Mono's just past it. Roboto's ring curls up off the
  baseline into a cut square to the stroke.
- **Spacing.** The gap between the ring's side and the bowl is half the
  counter's width: 1.07 strokes in Regular and 0.50 in Bold. The reference
  fonts' gaps are 0.36 (DM Mono) to 0.72 (JetBrains Mono) of their counters.
  The counter is 0.31 of the cell wide in Regular and 0.21 in Bold, against
  their 0.27 to 0.35 and 0.19 to 0.25.

Italics build the same design from their own `d`, `O`, and `m` and slant it,
so the stem stands at the italic angle.
