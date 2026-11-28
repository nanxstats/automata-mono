# Automata Mono

Automata Mono is a coding font based on
[Roboto Mono](https://github.com/googlefonts/RobotoMono), with
[Fira Code](https://github.com/tonsky/FiraCode) programming ligatures added by
[Ligaturizer](https://github.com/ToxicFrog/Ligaturizer) and 17 glyph
customizations. Everything else is Roboto Mono, unchanged.

The family ships ten static TrueType styles from Thin to Bold (100–700) with
matching italics, marked fixed-pitch and hinted with
[ttfautohint](https://freetype.org/ttfautohint/).

Full documentation—glyph specifications, ligature details, build pipeline,
validation checks, and Python API reference—is available at
[nanx.me/automata-mono](https://nanx.me/automata-mono/).

## Install

Install with Homebrew on macOS:

```sh
brew install --cask nanxstats/tap/font-automata-mono
```

Or install the `fonts/AutomataMono-*.ttf` files with your OS font manager and
select **Automata Mono**.

Ligatures use the OpenType `calt` feature, which most editors and terminals
enable when ligatures are turned on (for example,
`"editor.fontLigatures": true` in VS Code). Turning `calt` off restores plain
operators with exact Roboto Mono shaping.

## Highlights

- **Redrawn glyphs:** straight-tail `,` `;` and `y`, larger evenly spaced `i`
  `j` dots, taller `t`, longer `[` `]`, straight-stem `a`, full-height `%`,
  slab-serif `r`, full-through `$` `¢`, spurred `G`, flat-tail `Q`, dotted `0`,
  footed `1`, open `6` `9`, flat hooks on `f` `g` `j` `t`, larger `.` `:` `;`
  `!` `?` `¡` `¿` dots, and flat-cut `e`. See
  [Glyph customizations](https://nanx.me/automata-mono/customizations/).
- **Programming ligatures:** 126 Fira Code (v3.1) ligatures in `calt` with
  operator stroke weights matched to Roboto Mono, italic slanting about the
  math axis, `||` fitted to Roboto's `|`, and `smcp` preserved across scripts.
  See [Ligatures](https://nanx.me/automata-mono/guide/ligatures/).
- **Upstream parity:** vertical metrics, line spacing, character coverage, and
  OpenType table structure stay identical to Roboto Mono. See
  [Metadata and release invariants](https://nanx.me/automata-mono/guide/metadata/).

## Building

Building the fonts requires Git, Make, [FontForge](https://fontforge.org/) with
Python, [ttfautohint](https://freetype.org/ttfautohint/), and
[uv](https://docs.astral.sh/uv/) (plus `woff2_compress` for building
documentation webfonts). On macOS:

```sh
brew install fontforge ttfautohint
make
```

- `make` builds and validates all ten styles.
- `make build` writes the compiled fonts and OFL notices to `fonts/`.
- `make check` validates tables, metadata, outlines, and HarfBuzz/CoreText
  shaping.
- `make proof` renders before/after comparison sheets to `build/proof/`.
- `make docs` generates WOFF2 webfonts and builds the documentation site to
  `site/`.

See [Building](https://nanx.me/automata-mono/development/building/) and
[Adding a glyph customization](https://nanx.me/automata-mono/development/adding-customizations/)
for full pipeline and contributor details.

## License

The fonts are licensed under the SIL Open Font License 1.1
([LICENSE](LICENSE)). The build copies Roboto Mono's and Fira Code's copyright
and license notices to `fonts/OFL-Roboto-Mono.txt` and
`fonts/OFL-Fira-Code.txt`; keep them with any redistributed fonts.
