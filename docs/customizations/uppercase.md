# Uppercase letters

## G { #spur-g }

**Module:** [`customizations.g_spur`](../reference/glyph_modules.md#customizations.g_spur)
(`SpurG`) · **Redraws:** `G`, `G.smcp`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>C G d 6  Ğ Ĝ Ģ Ġ</span>
    <span class="specimen-italic">C G d 6  Ğ Ĝ Ģ Ġ</span>
    <span class="specimen-smcp">g ğ ĝ ģ</span>
  </div>
</div>

Roboto's bowl sweeps out to the stem's outer edge, and the stem stops above the
baseline, as in Source Code Pro, so `G` has no spur. The stem now runs straight
down to the baseline and is cut flat, as in IBM Plex Mono, DM Mono, and Geist
Mono.

Those fonts join the bowl to the stem as in their own `d`, scaled up: `G`'s
crotch sits 0.13 to 0.30 of the cap height up, 0.8 to 1.1 times the fraction of
the x-height at which `d`'s sits. Automata Mono's `G` takes Roboto's own `d`
join the same way, with its heights scaled by the cap height over the x-height
and its width fitted between the bottom of the bowl and the stem:

- **Crotch.** The bowl's outer edge meets the stem 0.105 of the cap height up
  in Regular through Bold (152 to 153 units), 0.128 in Light, and 0.150 in
  Thin—the same fractions of the x-height at which `d`'s does.
- **Counter.** Curves up into the stem at 343 (Thin) to 433 (Bold) units
  instead of 181 to 270, so the bowl keeps its stroke into the stem. In Bold,
  it rounds up almost to the bar, as in IBM Plex Mono.
- **Stem.** Both edges continue upstream's lines to the baseline. The bar, the
  top of the bowl, and the terminal are unchanged.

At 11 to 14 px, the stem reaches the baseline as a square corner that `C` and
`6` lack. `Ğ`, `Ĝ`, `Ģ`, `Ġ`, and the small capital `G` (`smcp`) follow; small
caps scale the join by the small-cap height instead.

---

## Q { #flat-tail-q }

**Module:** [`customizations.q_tail`](../reference/glyph_modules.md#customizations.q_tail)
(`FlatTailQ`) · **Redraws:** `Q`, `Q.smcp`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>O Q  0xQ</span>
    <span class="specimen-italic">O Q  0xQ</span>
    <span class="specimen-smcp">o q</span>
  </div>
</div>

Roboto's tail leans 40 to 46 degrees, and its end is cut square to the stroke.
JetBrains Mono and DM Mono cut their straight tails flat: JetBrains Mono's
leans 59 degrees and DM Mono's 46 to 48, with flat ends 1.0 to 1.3 times as
wide as the bowl's stroke. Automata Mono's tail now leans 50 degrees and is cut
flat, keeping Roboto's thickness and depth (246 to 263 units below the
baseline):

- **End.** 1.05 (Bold Italic) to 1.30 (Thin) strokes wide. Cut flat at Roboto's
  angle, it would be up to 1.5 strokes wide and end in a sharp corner.
- **Position.** The end's right corner sits under the bowl's right edge, as in
  those fonts: JetBrains Mono's ends up to 31 units past it, and DM Mono's up
  to 37 short of it. Roboto's ranges from 37 units short (Thin) to 61 past
  (Bold). In Regular through Bold, the tail moves 66 to 150 units toward the
  middle of the bowl. Its center line now crosses the baseline 0.31 to 0.39 of
  the bowl's half-width right of center, against 0.51 to 0.59 upstream and 0.23
  to 0.36 in those fonts. In Thin, it moves 33 units right.
- **Bowl.** The bowl's outer edge is closed under the old tail with one curve,
  tangent to Roboto's on both sides, and the new tail leaves it there. The rest
  of the bowl and the counter are unchanged.

The small capital `Q` (`smcp`) follows.
