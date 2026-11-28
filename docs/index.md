# Automata Mono

A coding font based on [Roboto Mono](https://github.com/googlefonts/RobotoMono),
with [Fira Code](https://github.com/tonsky/FiraCode) programming ligatures added
by [Ligaturizer](https://github.com/ToxicFrog/Ligaturizer) and 17 glyph
customizations across ten static styles (Thin to Bold, upright and italic).
Everything else is Roboto Mono, unchanged.

<div class="specimen specimen-ligatures">
<div>for (int i = 0; i &lt;= j; i++) { a[i] = !ok ? fix(t, y) % 196 : 0; }</div>
<div>return Get($arg, Q, 0xC6) -&gt; value !== null || fallback &gt;= 1;</div>
</div>

## Quick install

Install with Homebrew on macOS:

```sh
brew install --cask nanxstats/tap/font-automata-mono
```

Or install the `fonts/AutomataMono-*.ttf` files directly with your OS font
manager and select **Automata Mono**. See [Styles](guide/styles.md) for the
full list of weights and [Ligatures](guide/ligatures.md) for editor settings
and OpenType features.

## What is documented here

- **[Guide](guide/styles.md)** — the ten styles, Fira Code ligature selection
  and adjustments, and font metadata invariants.
- **[Glyph customizations](customizations/index.md)** — design rationale,
  measurements, and affected composites for every redrawn glyph.
- **[Development](development/building.md)** — build pipeline, pinned upstream
  revisions, automated validation, and authoring new glyph customizations.
- **[API reference](reference/index.md)** — auto-generated documentation for the
  Python build, finalization, validation, proof, and customization modules
  under `scripts/`.

## License

Automata Mono is licensed under the SIL Open Font License 1.1 (`LICENSE`).
Redistributions must retain `fonts/OFL-Roboto-Mono.txt` and
`fonts/OFL-Fira-Code.txt`.

