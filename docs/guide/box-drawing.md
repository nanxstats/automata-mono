# Box drawing

Each style includes all 128 Box Drawing characters (U+2500–U+257F) and all 32
Block Elements (U+2580–U+259F) from
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (v2.304), fitted
to Roboto Mono's cell. Table borders, tree views, progress bars, and charts
line up with the text around them:

```text
shape: (3, 3)
┌──────────┬─────┬───────┐   ╭─────────╮   ╔═══╦═══╗   ┏━━━┳━━━┓
│ name     ┆ n   ┆ ratio │   │ project │   ║ a ║ b ║   ┃ x ┃ y ┃
│ ---      ┆ --- ┆ ---   │   ╰────┬────╯   ╠═══╬═══╣   ┣━━━╋━━━┫
│ str      ┆ u32 ┆ f64   │        ├─ src   ║ c ║ d ║   ┃ z ┃ w ┃
╞══════════╪═════╪═══════╡        └─ docs  ╚═══╩═══╝   ┗━━━┻━━━┛
│ alpha    ┆ 12  ┆ 0.25  │
│ beta     ┆ 7   ┆ 0.5   │   ▁▂▃▄▅▆▇█   ░░▒▒▓▓██   ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█
│ gamma    ┆ 30  ┆ 1.0   │   73%|███████▎  | 73/100 [00:12<00:04]
└──────────┴─────┴───────┘
```

## Why the font needs them

Roboto Mono has no glyphs in either block. Text that uses them, such as a
Polars or Rich table, gets those characters from the next font in the font
stack, and that font's cell is rarely Roboto Mono's 0.600 em. SF Mono's is
0.618 em, so on macOS a border row made of 80 borrowed characters comes out
about two cells wider than a text row with 5 of them, and the column
separators drift further out of line from left to right. Consolas, at about
0.55 em, makes border rows shorter instead.

## Why JetBrains Mono

Fira Code, which already supplies the ligatures, and Geist Mono also cover both
blocks. JetBrains Mono's glyphs fit Roboto Mono best:

| Donor | Cell (em) | Shape vs Roboto Mono | Overshoot | Joins up to | Strokes |
| --- | --- | --- | --- | --- | --- |
| JetBrains Mono 2.304 | 0.600 × 1.320 | Within 0.1% | 0.1 em at each end | 1.52 | Same in every weight |
| Geist Mono 1.9.2 | 0.600 × 1.300 | 1.4% shorter | 0.005 em | 1.33 | Follow the weight |
| Fira Code 6.2 | 0.615 × 1.231 | 10% wider | 0.10 em above, 0.21 em below | 1.65, unevenly | Same in every weight |

- **Cell shape.** Roboto Mono's cell is 0.600 em wide and 1.319 em tall (1229
  by 2701 units). JetBrains Mono drew its glyphs for a cell of the same shape,
  so a scale fits them with no distortion and nothing to clip. Fira Code's
  cell is 10% wider for its height, so its glyphs would need uneven stretching
  and trimming.
- **Line height.** Overshoot is how far vertical lines run past the line box,
  which sets the loosest line height at which they still join. Text is often
  set looser than the font's own 1.319: Zensical sets code blocks at 1.5, and
  VS Code defaults to 1.5 on macOS. Geist Mono's lines stop at its line box,
  so they break into dashes there.
- **Fira Code's age.** The Fira Code revision that Ligaturizer pins (v3.1)
  differs from the latest (6.2) only in `╱` `╲` `╳`, which v5 redrew to run
  corner to corner, so a newer Fira Code would not change the fit.

## Fitting

[`box_drawing`](../reference/box_drawing.md) scales JetBrains Mono's outlines
onto Roboto Mono's cell, with no other change:

- **Scale.** x maps JetBrains Mono's 600-unit cell onto the cell width (1229
  upright, 1202 italic); y maps its line box, between the Windows descent and
  ascent, onto Roboto Mono's (−555 to 2146).
- **Upright in italic styles.** The glyphs are not slanted, so vertical lines
  still join from line to line. Italic styles fit them to their narrower cell.
- **Overshoot.** Lines that leave the cell keep JetBrains Mono's overshoot:
  horizontal lines run 0.02 em into the neighboring cells, and vertical lines
  run 0.1 em past the line box at each end, so they join at line heights up to
  1.52. Block elements and shades stay inside the line box, like JetBrains
  Mono's, so they tile only when set solid.
- **Block elements clamped to the cell.** The upper-left corner of JetBrains
  Mono's `▜` (U+259C) juts 0.01 em into the previous cell; clamping block
  elements to the cell they fill corrects it and leaves the other 31 as they
  were.

## Weight

JetBrains Mono draws box drawing at one weight for all its styles (light lines
0.1 em, heavy lines 0.2 em), so every Automata Mono style shares it. A box drawn
in bold joins one drawn in regular, but the lines are heavier than Thin and
Light text and a little lighter than Bold text.

## Diagonals

JetBrains Mono's `╱` `╲` `╳` span 0.8 of the line box rather than running
corner to corner, so diagonal lines do not join from one line to the next.
Automata Mono keeps their design.
