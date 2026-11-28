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
