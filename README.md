# Automata Mono

Automata Mono is a coding font based on
[Roboto Mono](https://github.com/googlefonts/RobotoMono), with
[Fira Code](https://github.com/tonsky/FiraCode) programming ligatures added by
[Ligaturizer](https://github.com/ToxicFrog/Ligaturizer), box drawing from
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), and glyph
customizations.
Ships 10 static TrueType styles from Thin to Bold with matching italics.

![Automata Mono character set and ligatures](docs/assets/images/specimen-1.png)

![Automata Mono styles, ligatures, and redrawn glyphs](docs/assets/images/specimen-2.png)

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

- **Redrawn glyphs:** See [Glyph customizations](https://nanx.me/automata-mono/customizations/).
- **Programming ligatures:** See [Ligatures](https://nanx.me/automata-mono/guide/ligatures/).
- **Box drawing:** See [Box drawing](https://nanx.me/automata-mono/guide/box-drawing/).
- **Upstream parity:** See [Metadata and release invariants](https://nanx.me/automata-mono/guide/metadata/).

## Building

Building the fonts requires Git, Make, FontForge with Python, ttfautohint,
and [uv](https://docs.astral.sh/uv/) (plus `woff2_compress` for documentation
webfonts and `pngquant` for specimen images). On macOS:

```sh
brew install fontforge ttfautohint woff2 pngquant
make
```

- `make` builds and validates all 10 styles.
- `make build` writes the compiled fonts and OFL notices to `fonts/`.
- `make check` validates tables, metadata, outlines, and HarfBuzz/CoreText shaping.
- `make proof` renders before/after comparison sheets to `build/proof/`.
- `make specimens` renders specimen images to `docs/assets/images/`.
- `make docs` generates WOFF2 webfonts and builds the documentation site to `site/`.

See [Building](https://nanx.me/automata-mono/development/building/) and
[Adding a glyph customization](https://nanx.me/automata-mono/development/adding-customizations/)
for full pipeline and contributor details.

## License

The fonts are licensed under the SIL Open Font License 1.1
([LICENSE](LICENSE)). The build copies Roboto Mono's, Fira Code's, and
JetBrains Mono's copyright and license notices to `fonts/OFL-Roboto-Mono.txt`,
`fonts/OFL-Fira-Code.txt`, and `fonts/OFL-JetBrains-Mono.txt`; keep them with
any redistributed fonts.
