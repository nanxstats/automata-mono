# Lowercase letters

## a { #straight-a }

**Module:** [`customizations.a_tail`](../reference/glyph_modules.md#customizations.a_tail)
(`StraightTailA`) · **Redraws:** `a`, `aogonek`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>a ą à á â ã ä å ā а ӑ ӓ</span>
    <span class="specimen-italic">a ą à á â ã ä å ā а ӑ ӓ</span>
  </div>
</div>

Below its straight part, Roboto's stem bends right into a spur that sticks out
30 to 45 units past the stem at the baseline. Italic stems also turn upright
there. The stem now continues straight to the baseline and is cut flat, as in
JetBrains Mono, DM Mono, and Source Code Pro, so italic stems keep their slant.

The bowl is unchanged. The foot's inner edge starts where the bowl meets the
stem, parallel to the outer edge. Roboto's bowl joins slightly inside the stem,
so the foot is 96% to 100% of the stem width in upright styles and 90% to 94%
in italics.

`ą` gets the same foot, and its ogonek moves up to 10 units sideways so that it
still hangs from the stem's outer corner. Accented and Cyrillic forms (`à` `á`
`â` `ã` `ä` `å` `ā` `ă` `ǻ` `ḁ` `ạ` `ả` `ấ` `ầ` `ẩ` `ẫ` `ậ` `ắ` `ằ` `ẳ` `ẵ`
`ặ`, `а` `ӑ` `ӓ`) follow.

---

## e { #flat-e }

**Module:** [`customizations.e_terminal`](../reference/glyph_modules.md#customizations.e_terminal)
(`FlatTerminalE`) · **Redraws:** `e`, `eogonek`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>c e ę s  è é ê ë ē е ё  æ œ ə</span>
    <span class="specimen-italic">c e ę s  è é ê ë ē е ё  æ œ ə</span>
  </div>
</div>

Roboto's `c` and `s` turn their strokes upright and cut them flat. `e` stops
its stroke while it still leans 43 (Bold) to 55 (Thin) degrees and cuts it
square to the stroke, so its terminal reads sheared next to theirs. JetBrains
Mono, Geist Mono, and DM Mono draw `e`'s terminal like their `c`'s, a little
lower. Automata Mono's `e` now does too:

- **Height.** The cut sits at 0.8 of the height of `c`'s lower cut: 262 units
  in Thin, 273 in Regular, and 296 in Bold. JetBrains Mono's sits at 0.75 to
  0.78 of its `c`'s, Geist Mono's at 0.82 to 0.83, and DM Mono's at 0.94 to
  0.98. Upstream, the terminal's top rises with weight, from 182 units in Thin
  to 327 in Bold. So the opening below the bar stays at Roboto's in Regular
  (211 units, now 215), narrows in Thin (395 to 315) and Light (303 to 265),
  and widens in Medium (161 to 181) and Bold (124 to 155).
- **Width.** The cut is as wide as `c`'s, as in those fonts: 54 units in Thin,
  175 in Regular, and 262 in Bold. That is 1.06 (Thin Italic) to 1.28 (Bold)
  times as wide as Roboto's square cut, as `c`'s terminal is wider than its
  stroke at the bottom.
- **Reach.** The outer corner sits where Roboto's terminal reaches furthest,
  11 (Italic) to 33 (Thin) units short of the end of the bar, so the spacing is
  unchanged.
- **Curves.** From the bottom of the bowl, each edge is `c`'s matching edge,
  stretched to end at the new cut, so the terminal curves up as `c`'s does. The
  bar, the eye, and the rest of the bowl are unchanged.

`ę` follows: where its ogonek joins the bowl, the bowl's edge now passes up to
13 units (Thin Italic) higher, and the end of the ogonek's edge moves with it.
Accented and Cyrillic forms (`è` `é` `ê` `ë` `ē` `ĕ` `ė` `ě` `ẹ` `ẻ` `ẽ` `ế`
`ề` `ể` `ễ` `ệ`, `е` `ѐ` `ё` `ӗ`) follow. `æ`, `œ`, and `ə` keep Roboto's
design.

---

## f, g, j, and t hooks { #flat-hooks }

**Module:** [`customizations.flat_hooks`](../reference/glyph_modules.md#customizations.flat_hooks)
(`FlatHooks`) · **Redraws:** `f`, `t`, `tbar`, `g`, `j`, `uni0237`, `ij`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>f g j t  l p  ŧ ť ţ ț ğ ĝ ģ ġ ĳ ȷ ĵ ǰ ј</span>
    <span class="specimen-italic">f g j t  l p  ŧ ť ţ ț ğ ĝ ģ ġ ĳ ȷ ĵ ǰ ј</span>
  </div>
</div>

Roboto's hooks curl on past the line they reach and end in a cut square to the
stroke, so they read as curly next to the straight tail of `y`. They now run
flat along the line into an upright cut, as in JetBrains Mono (all four), Geist
Mono (`f`, `j`, `t`), and DM Mono (`j`, `t`):

- **Line.** Upstream, the hooks overshoot their line as round letters do: `f`'s
  rises 21 (Thin) to 46 (Bold Italic) units above the top of `l`, `t`'s dips 19
  to 21 below the baseline, and `j`'s 21 to 23 and `g`'s 10 to 20 below the
  bottom of `p`. Those fonts sit flat hooks on the line, so each hook moves
  along its stem by its overshoot. The curve out of the stem keeps its shape up
  to where it runs level, and the stroke keeps its thickness there: 157 units
  in Regular, 151 for `g`.
- **Cut.** Each hook ends where upstream's reaches furthest, so the spacing is
  unchanged and `r`'s arm, which [`slab-r`](#slab-r) runs flat by the same
  rule, still ends level with `f`'s hook. Those fonts end `f`'s and `t`'s hooks
  level with their crossbars, within 0.02 of the cell; Roboto's reach 78 and 41
  units past them in Regular.

`ŧ`, `ť`, `ţ`, `ț`, `ğ`, `ĝ`, `ģ`, `ġ`, `ĳ`, `ȷ`, `ĵ`, `ǰ`, and Cyrillic `ј`
follow.

---

## i and j dots { #tittles }

**Module:** [`customizations.tittle`](../reference/glyph_modules.md#customizations.tittle)
(`Tittles`) · **Redraws:** `i`, `j`, `iogonek`, `ij`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>i j  į ĳ ị  і ј  ï ĵ</span>
    <span class="specimen-italic">i j  į ĳ ị  і ј  ï ĵ</span>
  </div>
</div>

Roboto keeps its dots at about the same height in every weight and grows them
downward, so heavier weights crowd the stem (the gap shrinks from 0.116 em in
Thin to 0.063 em in Bold). At small sizes, the dot blurs into the stem.
Automata Mono places every dot 225 units (0.11 em) above the stem, between
JetBrains Mono (about 0.10 em) and Fira Code (about 0.13 em). Heavier dots grow
upward, like theirs.

- **Size.** Roboto's dots are also small for their stems. Dot width over stem
  width in Regular is 1.20, against 1.57 to 1.67 in JetBrains Mono, IBM Plex
  Mono, DM Mono, and Source Code Pro. Dots are scaled up 15% from the bottom,
  keeping the gap. That gives 1.38 in Regular and puts Light and Bold in the
  range of those fonts. A larger scale would overshoot in Light and Bold. The
  dieresis and dot accent keep their size.
- **Position.** JetBrains Mono, DM Mono, and Source Code Pro place their dots
  about 0.009 em left of the stem center. That offsets the top serif of `i` and
  the hook of `j`, which pull the letter's mass left. Roboto centers its dots
  within 0.004 em; Automata Mono uses 0.009 em (18 units).
- **Shape.** In upstream `RobotoMono-Medium`, `i`'s 18-point dot has a
  lower-right kink from mismatched point layouts between the Regular and Bold
  masters. Single-dot glyphs (`i`, `j`, `į`) all draw from `j`'s clean
  12-point oval so `i` stays symmetric in Medium as well (`ĳ` keeps its own
  narrower pair).

`į`, `ĳ`, `ị`, and Cyrillic `і` `ј` follow. Accented forms that use dotless `ı`
or `ȷ` (`í`, `ï`, `ĵ`, etc.) are unaffected.

---

## r { #slab-r }

**Module:** [`customizations.r_serifs`](../reference/glyph_modules.md#customizations.r_serifs)
(`SlabR`) · **Redraws:** `r`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>i r f  ŕ ř ŗ  rw r% ww</span>
    <span class="specimen-italic">i r f  ŕ ř ŗ  rw r% ww</span>
  </div>
</div>

Roboto Mono gives `i`, `j`, and `l` slab serifs but leaves `r` a bare stem,
with a wide gap on its left. `r` now gets a flag at the x-height and a foot bar
on the baseline, as in IBM Plex Mono, DM Mono, and Geist Mono. Both have the
thickness of `i`'s flag and foot in each weight. The proportions are measured
from those three fonts:

- **Stem.** Moves 110 to 120 units right, to 0.10 of the cell left of `i`'s
  stem (0.08 to 0.11 in those fonts). Upstream, it sits 0.20 left of `i`'s,
  which leaves no room for a flag.
- **Flag.** 0.75 as long as `i`'s (0.68 to 0.81).
- **Foot.** Starts below the end of the flag and reaches 1.25 times as far
  right of the stem as left of it (1.22 to 1.32).
- **Arm.** Upstream, `r`'s arm stops 0.047 of the cell short of `f`'s hook.
  JetBrains Mono ends the two together, and in IBM Plex Mono, DM Mono, and
  Geist Mono, `r`'s arm reaches 0.01 to 0.07 of the cell further. The arm now
  reaches as far as `f`'s hook, 30 to 58 units further than upstream. The
  shoulder narrows to 0.85 to 0.89 of its width to make room for the stem. The
  tightest gap after `r` is 145 units in Regular (`r%`, `rw`) and 105 in Bold
  (`rw`), against 85 for Roboto's own `ww` in Regular.
- **Terminal.** Roboto's arm curves slightly downward past the top of the
  shoulder into a cut that leans 6.7 (Thin) to 8.4 (Bold) degrees from
  upright, and 3.6 to 5.2 from the slant in italics, so its terminal reads
  sheared next to `f`'s hook, which now ends in an upright cut. IBM Plex Mono,
  DM Mono, and Geist Mono run the arm flat into an upright cut. The arm now
  does too, by the rule of [`flat-hooks`](#flat-hooks): the shoulder moves
  down the stem by its overshoot, 20 to 22 units, so the top of the arm sits
  flush with the top of the stem and flag, as in IBM Plex Mono and Geist Mono.
  It keeps its thickness where it runs level (184 units in Regular) and ends
  in an upright cut aligned with `f`'s hook.

`ŕ`, `ř`, and `ŗ` follow, and their accents move with the stem. Relative to the
stem, Roboto already places the acute and caron where those fonts do, and the
comma of `ŗ` stays under the stem, as in `ļ`. At 11 and 12 px, `r` reads close
to a small capital `I`, as it does in those fonts.

---

## t stem { #taller-t }

**Module:** [`customizations.t_top`](../reference/glyph_modules.md#customizations.t_top)
(`TallerT`) · **Redraws:** `t`, `tbar`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>t + f H  ŧ ť ţ ț</span>
    <span class="specimen-italic">t + f H  ŧ ť ţ ț</span>
  </div>
</div>

A short stem makes `t` read close to `+` and `f` at small sizes (upstream rises
70% of the way from x-height to cap height in Regular through Bold, and 78% in
Thin). The stem top moves up to 86% of the way from x-height to cap height, 1404
units in every weight, 60 units higher in Regular through Bold and 30 in
Thin, as in JetBrains Mono. Fira Code is at about 80%.

The reference is the cap height because Roboto's ascenders rise above it, so
`t` stays shorter than the capitals. The crossbar is unchanged. `ŧ`, `ť`, `ţ`,
and `ț` follow; the apostrophe of `ť` keeps its clearance.

---

## y { #straight-y }

**Module:** [`customizations.y_tail`](../reference/glyph_modules.md#customizations.y_tail)
(`StraightTailY`) · **Redraws:** `y`

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>y p q  ý ŷ ÿ ỳ ỵ ỷ ỹ  у ў ӯ ӱ ӳ</span>
    <span class="specimen-italic">y p q  ý ŷ ÿ ỳ ỵ ỷ ỹ  у ў ӯ ӱ ӳ</span>
  </div>
</div>

The right stroke continues straight to the descender of `p` and `q` and is cut
flat, as in JetBrains Mono and DM Mono. The arms are unchanged.

- **Optical width.** Roboto Mono tapers `y`'s right arm as it descends into the
  join, from 207 units at the x-height to 177 at the crotch and 170 at the outer
  junction in Regular, and from 307 to 273 and 262 in Bold, so the crossing does
  not darken. Continuing the tail at the arm's top width undoes that taper,
  making the tail bulge wider than the lower arm and pushing the corner up to
  93 to 109 units above the baseline. Instead, the tail's left edge leaves
  upstream's junction directly, parallel to the outer right edge, just as
  [`straight-a`](#straight-a) keeps the bowl junction on `a`. That gives a
  tail width of 82% to 88% of the top width in Light through Bold (62 units in
  Thin, 170 in Regular, 223 in Medium, 262 in Bold; 96% to 100% in Thin and
  Thin Italic, where the hairline arms barely taper), or 0.84 to 0.90 of `n`'s
  stem perpendicularly.
- **Junction.** Keeping upstream's corner leaves the intersection low, 2 units
  above the baseline in Thin, 51 in Regular (4.7% of the x-height), 46 in Bold
  (4.3%), and up to 62 in Italic, matching the clean, open join of JetBrains
  Mono (5.5% to 6.2% of the x-height, with vertical join depth 1.07 and 1.04
  stems in Regular and Bold against 1.09 and 1.05 here).

Accented and Cyrillic forms (`ý` `ŷ` `ÿ` `ỳ` `ỵ` `ỷ` `ỹ`, `у` `ў` `ӯ` `ӱ` `ӳ`)
follow.
