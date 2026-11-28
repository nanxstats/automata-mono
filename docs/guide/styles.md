# Styles

Automata Mono ships ten static TrueType styles spanning Thin (100) through Bold
(700) with matching italics, following Roboto Mono's exact naming scheme (the
regular italic is named `Italic`).

| Weight | Upright | Italic |
| --- | --- | --- |
| Thin (100) | `AutomataMono-Thin.ttf` | `AutomataMono-ThinItalic.ttf` |
| Light (300) | `AutomataMono-Light.ttf` | `AutomataMono-LightItalic.ttf` |
| Regular (400) | `AutomataMono-Regular.ttf` | `AutomataMono-Italic.ttf` |
| Medium (500) | `AutomataMono-Medium.ttf` | `AutomataMono-MediumItalic.ttf` |
| Bold (700) | `AutomataMono-Bold.ttf` | `AutomataMono-BoldItalic.ttf` |

## Specimen

Rendered live using the repository's compiled Automata Mono webfonts:

<div class="specimen specimen-waterfall">
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Thin 100</span>
    <span class="specimen-w100">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Thin Italic</span>
    <span class="specimen-w100 specimen-italic">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Light 300</span>
    <span class="specimen-w300">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Light Italic</span>
    <span class="specimen-w300 specimen-italic">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Regular 400</span>
    <span class="specimen-w400">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Italic</span>
    <span class="specimen-w400 specimen-italic">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Medium 500</span>
    <span class="specimen-w500">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Medium Italic</span>
    <span class="specimen-w500 specimen-italic">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Bold 700</span>
    <span class="specimen-w700">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
  <div class="specimen-waterfall-row">
    <span class="specimen-label">Bold Italic</span>
    <span class="specimen-w700 specimen-italic">0169 aefgijqrt y GQ $% [.,;:!?] -> != ===</span>
  </div>
</div>

## Geometry and metrics

- **Units per em:** 2048 UPM, matching upstream Roboto Mono.
- **Cell advance:** 1229 units in upright styles and 1202 units in italics, read
  directly from each source font rather than hard-coded.
- **Italic angle:** 10 degrees, matching Roboto Mono Italic. Every glyph
  customization and ligature slants to match.
- **Vertical metrics and character map:** Unchanged from Roboto Mono.
