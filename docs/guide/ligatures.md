# Ligatures

Each style includes 120
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (v2.304)
programming ligatures in the OpenType `calt` feature. Every ligature keeps one
cell per character: the characters before the last become empty spacer glyphs,
and the last becomes a glyph that draws the whole ligature back across their
cells.

## Specimen

<div class="specimen">
  <div class="specimen-label">calt enabled</div>
  <div class="specimen-ligatures">-&gt; &lt;- =&gt; != === &lt;= &gt;= // |&gt; &lt;| || :: ... /* */ &lt;!-- --&gt;</div>
  <div class="specimen-label" style="margin-top: 0.6rem;">calt disabled</div>
  <div class="specimen-ligatures specimen-no-calt">-&gt; &lt;- =&gt; != === &lt;= &gt;= // |&gt; &lt;| || :: ... /* */ &lt;!-- --&gt;</div>
</div>

## Enabling ligatures

Programming ligatures live in the OpenType `calt` (Contextual Alternates)
feature. Most editors and terminals enable `calt` when ligatures are turned on:

=== "VS Code"

    ```json
    {
      "editor.fontFamily": "'Automata Mono', monospace",
      "editor.fontLigatures": true
    }
    ```

=== "CSS"

    ```css
    code, pre {
      font-family: "Automata Mono", monospace;
      font-variant-ligatures: contextual;
      font-feature-settings: "calt" 1;
    }
    ```

Turn off `calt` (`"editor.fontLigatures": false` or
`font-feature-settings: "calt" 0`) to show plain operators. With `calt`
disabled, every character shapes identically to Roboto Mono.

## Why JetBrains Mono

Automata Mono took its ligatures from Fira Code until JetBrains Mono replaced
it ([#42](https://github.com/nanxstats/automata-mono/issues/42)). Fira Code
cuts the ends of diagonal strokes square to the stroke, so `<-`, `>=`, `!=`,
and `//` ended in 45-degree corners. JetBrains Mono cuts them flat, as Roboto
Mono's own `<`, `>`, and `/` and Automata Mono's redrawn glyphs are cut:
horizontally on slashes and vertically on arrowheads.

| Donor | Diagonal stroke ends | Cell (em) | Operator center (2048 UPM) | Lightest weight |
| --- | --- | --- | --- | --- |
| JetBrains Mono 2.304 | Flat | 0.600 | 676 | Thin |
| Fira Code 3.1 | Square to the stroke | 0.615 | 657 | Light |
| Roboto Mono 3.001 | Flat | 0.600 | 676 (`+`) | Thin |

- **Cell.** JetBrains Mono draws its ligatures for a cell of Roboto Mono's
  width, so a uniform scale fits them. Fira Code's cell is 2.5% wider, so its
  ligatures had to be squeezed.
- **Height.** JetBrains Mono centers its operators where Roboto Mono centers
  `+` in every weight. Roboto Mono's `-`, `=`, and `<` sit a little lower and
  vary with weight (616 to 668), so no single shift would fit them all; the
  ligatures keep JetBrains Mono's height.
- **Weights.** JetBrains Mono has eight weights from Thin, so every style gets
  its own, and Thin's ligatures come much closer to Thin text.
- **One donor.** JetBrains Mono already supplies
  [box drawing](box-drawing.md), so the build no longer needs Fira Code or
  Ligaturizer.

## The ligature set

The set and its precedence are those Automata Mono had with Fira Code, less
six sequences that JetBrains Mono does not draw: `%%`, `**`, `.-`, `!!.`,
`..=`, and `<<->>`. JetBrains Mono's other ligatures, such as `{{` and `/**`,
are not added.

Ligatures are tried longest first, so `===` is one ligature, not `==`
followed by `=`. Where two ligatures of the same length overlap, the order of
`LIGATURES` in [`config`](../reference/config.md) decides: `!=>` reads as
`!=` then `>`. A sequence inside or at the start of a longer run of its first
or last character stays plain: `====` and `<!---` have no ligature, and
`->>>` shows `-` and the `>>>` ligature. Each ligature replaces its whole
sequence in one step, so an overlap never leaves a character blank.

## Exclusions

Ten JetBrains Mono ligatures are deliberately excluded to avoid visual
ambiguity in common operators and punctuation sequences:

<div class="specimen specimen-glyphs">
&amp;&amp;  ~@  \/  .?  ?:  ?=  ?.  ??  ;;  /\
</div>

## Weight matching

Roboto Mono draws its operators lighter than its letters: 0.82 to 0.99 of the
stem of `n`, against about 0.95 in every JetBrains Mono weight. Each style
takes the JetBrains Mono weight whose operator strokes fall between Roboto
Mono's operators and its letter stems, or come closest: as heavy as the
operators a ligature replaces, and no heavier than the letters around it.

| Automata Mono | JetBrains Mono | Roboto Mono operators | Roboto Mono `n` stem | JetBrains Mono operators |
| --- | --- | --- | --- | --- |
| Thin | Thin | 54 | 55 | 98 |
| Light | ExtraLight | 110 | 120 | 129 |
| Regular | Regular | 165 | 185 | 175 |
| Medium | SemiBold | 205 | 239 | 209 |
| Bold | Bold | 230 | 279 | 242 |

Strokes are in 2048 UPM units; operator strokes are the geometric mean of the
strokes of `-`, `=`, `+`, `|`, `!`, `<`, and `/`. For Light, JetBrains Mono
ExtraLight is 7% heavier than the letters, and Thin 11% lighter than the
operators. Thin's ligatures, from JetBrains Mono's lightest weight, are still
1.8 times as heavy as its operators (Fira Code's lightest was 2.3 times).

## Outline adjustments

Ligature outlines are JetBrains Mono's own. Where JetBrains Mono builds a
ligature from its other glyphs, such as `::` from two colons, the outline is
decomposed: Roboto Mono has glyphs of the same names, which JetBrains Mono's
offsets do not fit. [`ligatures`](../reference/ligatures.md) then applies
three adjustments:

- **Fitting.** x is scaled from JetBrains Mono's cell to the style's (1229
  units upright, 1202 italic), and y by the ratio of the ems (2048 to 1000),
  so the ligatures keep JetBrains Mono's height and proportions.
- **Italic slanting.** In italic styles, ligature outlines are slanted about
  the math axis (the vertical midpoint of `=`) to match Roboto Mono's italic
  operators.
- **`||` height fitting.** `||` is scaled vertically to match the height of
  Roboto Mono's `|`. JetBrains Mono's bar stands 0.1 em higher, so `a || b`
  would not match `a | b`. The bars are vertical, so their stroke width is
  preserved.

Ligatures keep JetBrains Mono's drawing of the characters inside them, so the
dots of `::` and `!!` and the strokes of `//` and `||` differ a little from
Automata Mono's `:`, `!`, `/`, and `|`.

## Script and language systems

`calt` is registered only under the script and language systems already
present in Roboto Mono's GSUB table. In OpenType, an explicit language system
does not inherit features from its script's default system, so registering
`calt` under any other language system would hide Roboto Mono's `smcp`
feature there.

## Small caps

Roboto Mono's `smcp` (Small Capitals) feature is preserved across every script
and language system that Roboto Mono supports, including the redrawn small
capitals `G` and `Q`:

<div class="specimen specimen-glyphs">
  <div class="specimen-pair">
    <span>Regular: GQ aegiqr</span>
    <span class="specimen-smcp">smcp: aegiqr</span>
  </div>
</div>
