# Installation

## Install the fonts

=== "Homebrew (macOS)"

    ```sh
    brew install --cask nanxstats/tap/font-automata-mono
    ```

=== "Manual"

    Download or copy `fonts/AutomataMono-*.ttf` from the repository and install
    them with your operating system's font manager (Font Book on macOS,
    `~/.local/share/fonts` on Linux, or Fonts settings on Windows).

Select **Automata Mono** in your editor or terminal. See [Styles](styles.md)
for the full list of weights and files.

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

## License and notices

The fonts are licensed under the SIL Open Font License 1.1 (`LICENSE`). The
build copies Roboto Mono's and Fira Code's copyright and license notices to
`fonts/OFL-Roboto-Mono.txt` and `fonts/OFL-Fira-Code.txt`. Keep those notices
with any redistributed copies of the fonts.
