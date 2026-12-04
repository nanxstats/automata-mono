# Digits

## 0 { #dotted-zero }

**Module:** [`customizations.zero_dot`](../reference/glyph_modules.md#customizations.zero_dot)
(`DottedZero`) · **Redraws:** `zero`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>0 Ø O  0xC6 100.00</span>
    <span class="specimen-italic">0 Ø O  0xC6 100.00</span>
  </div>
</div>

Roboto slashes its zero, so it reads close to `Ø` and the slash darkens it at
small sizes. The zero now has a round dot in the middle of its counter, as in
JetBrains Mono, IBM Plex Mono, and Source Code Pro:

- **Dot.** Uses the style's own upstream period, scaled down, so it keeps
  Roboto's dot shape in every weight. It is 0.85 as wide as the period, making
  it 0.44 as wide as the counter in Regular (against 0.39 to 0.48 in those
  fonts and Fira Mono). Roboto's period grows faster with weight than the
  counter of `0`, so the dot is capped at 0.6 of the counter width, as in those
  fonts' Bold (0.52 to 0.66). Medium and Bold reach that limit. Dots are 101
  units wide in Thin, 249 in Regular, 279 in Medium, and 232 in Bold.
- **Counter.** The slash cut the counter in two. Each side is closed with one
  curve tangent to both halves, or a straight line in Bold, where the halves
  end on the counter's straight sides. In Light, interpolated between masters
  that the slash cuts in different places, the counter narrows by up to 9 units
  next to the slash; that narrowing is smoothed out. The outer outline is
  unchanged.

At 11 to 14 px, the dot is one to two pixels across in Regular, lighter than
the slash. In Bold at 11 and 12 px, it runs into the sides of the counter as
the slash did, but `0` stays narrower than `O`.

---

## 1 { #footed-one }

**Module:** [`customizations.one_foot`](../reference/glyph_modules.md#customizations.one_foot)
(`FootedOne`) · **Redraws:** `one`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>1 l I  101 111  ¹ ½ ¼ ⅛</span>
    <span class="specimen-italic">1 l I  101 111  ¹ ½ ¼ ⅛</span>
  </div>
</div>

Roboto's `1` stands on a bare stem. It now has a foot bar on the baseline, as
in JetBrains Mono and IBM Plex Mono, so `1` matches `l` and `r`.

The foot is `l`'s own, with its thickness and ends, so `1` and `l` line up in a
column of code. The stem stays where it is, so the foot reaches 1.15 to 1.17
times as far left of the stem as right of it (1.22 in JetBrains Mono).

The flag is unchanged: it already reaches as far left as the foot, from 5 units
short (Regular) to 28 past (Bold Italic), as JetBrains Mono's does. Its slope
keeps `1` apart from `l`, whose flag is level, at small sizes. `¹` and the `1`
in `½` `¼` `⅛` keep Roboto's design.

---

## 6 and 9 { #open-six-nine }

**Module:** [`customizations.open_six_nine`](../reference/glyph_modules.md#customizations.open_six_nine)
(`OpenSixNine`) · **Redraws:** `six`, `nine`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>6 9 7  69 96 679</span>
    <span class="specimen-italic">6 9 7  69 96 679</span>
  </div>
</div>

Roboto's `6` and `9` curve their strokes out of tall, asymmetric bowls and end
them in an upright cut. They now have the open design of JetBrains Mono: a
symmetric bowl drawn from `o` with a straight stroke, cut flat.

- **Bowl.** Drawn from `o`'s outer contour and counter, fitted to upstream `6`'s
  width (885 units in Thin, 920 in Regular, 993 in Bold) and 0.60 of the figure
  height (874 units, against 0.62 in JetBrains Mono and 0.66 to 0.68 in
  upstream Roboto Mono). It keeps `o`'s wall thicknesses and baseline overshoot
  (20 to 23 units) and sits centered horizontally in the figure box. Its
  symmetric counter has a height-to-width ratio of 1.01 to 1.10 across all
  styles (1.08 in Regular and 1.02 in Bold, against 1.06 and 1.05 in JetBrains
  Mono, 1.06 in Google Sans Code, and 1.12 to 1.29 in upstream Roboto Mono).
- **Stroke.** Leans 60 degrees, as in JetBrains Mono (58 to 61); Google Sans
  Code's leans 48 to 53 and is cut square to the stroke. Its outer edge leaves
  the bowl at its tangent, and it is as thick as the leg of `7` at its flat
  end: 176 units in Regular, 50 in Thin, and 266 in Bold. Along the stroke's
  normal, `o`'s bowl wall already matches that thickness within 2% in Regular
  and Bold (and within 7.4 units across all styles), so the stroke's inner edge
  runs aligned with the counter without distorting it, meeting the top of the
  bowl from its summit in Bold to 64 units below it in Thin. It is cut flat at
  the figure height (`6`) and on the baseline (`9`), where `7`'s bar and leg
  end.
- **Symmetry.** `9` is `6` turned half a turn about the center of the figure
  box (`cell / 2`, `figure height / 2`), preserving italic slant, contour
  direction, and mirrored side bearings.
