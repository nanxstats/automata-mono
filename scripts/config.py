"""Project settings shared by the FontForge build and the uv tools.

Standard library only: FontForge's embedded Python and the uv environment
both import this module.
"""

from pathlib import Path

FAMILY = "Automata Mono"
POSTSCRIPT_FAMILY = "AutomataMono"
VERSION = "1.000"
VENDOR_ID = "UKWN"
URL = "https://github.com/nanxstats/automata-mono"

UPSTREAM_FAMILY = "Roboto Mono"
UPSTREAM_POSTSCRIPT_FAMILY = "RobotoMono"

WEIGHTS = {"Thin": 100, "Light": 300, "Regular": 400, "Medium": 500, "Bold": 700}
# Upstream style names; the regular italic is plain "Italic".
STYLES = tuple(
    ("Italic" if weight == "Regular" else weight + "Italic") if italic else weight
    for weight in WEIGHTS
    for italic in (False, True)
)

# JetBrains Mono supplies the programming ligatures, and box drawing and block
# elements (see below). Its ligatures are drawn for a cell of Roboto Mono's
# width, at the height of Roboto Mono's +, and cut the ends of diagonal strokes
# flat as Roboto Mono does.
JETBRAINS_FAMILY = "JetBrains Mono"

# JetBrains Mono weight that supplies each style's ligatures. Roboto Mono draws
# its operators lighter than its letters (0.82 to 0.99 of n's stem, against
# about 0.95 in every JetBrains Mono weight), so each style takes the weight
# whose operator strokes (- = + | ! < /) fall between Roboto Mono's operators
# and its letter stems, or come closest: as heavy as the operators a ligature
# replaces, and no heavier than the letters around it. JetBrains Mono Thin, the
# lightest, is still 1.8 times as heavy as Roboto Mono Thin's operators.
JETBRAINS_WEIGHTS = {
    "Thin": "Thin",
    "Light": "ExtraLight",
    "Regular": "Regular",
    "Medium": "SemiBold",
    "Bold": "Bold",
}

# Programming ligatures, in the order calt tries them: longer sequences first,
# so that === is not read as == followed by =. Where two sequences of the same
# length overlap, the earlier one wins: != then > in !=>. This is the set and
# order Automata Mono had with Fira Code ligatures, less the six that JetBrains
# Mono does not draw (%% ** .- !!. ..= <<->>).
# fmt: off
LIGATURES = (
    # Four characters
    "####", "<!--", "<==>", "<|||", "|||>",
    # Three
    "_|_", "///", "/==", "+++", "...", "..<", "#_(", "###", "</>", "<+>", "<<<", "<<-",
    "<<=", "<-<", "<--", "<->", "<-|", "<=<", "<=>", "<==", "<=|", "<$>", "<|>", "<||",
    "<*>", "<~>", "<~~", "-<<", "---", "-->", "->>", ">->", ">>-", ">>>", ">>=", ">=>",
    "!==", "=/=", "=<<", "=>>", "=!=", "==>", "===", "=:=", "::=", ":::", "|->", "|=>",
    "||-", "||>", "||=", "***", "~~>",
    # Two
    "__", "//", "/>", "/=", "/*", "++", "+>", "..", ".=", "#_", "#?", "#(", "##", "#!",
    "#=", "#:", "#[", "#{", "</", "<+", "<<", "<-", "<>", "<=", "<$", "<:", "<|", "<*",
    "<~", "-<", "--", "->", "-|", "-~", ">-", ">>", ">=", ">:", "!!", "!=", "=>", "==",
    "$>", ":<", ":>", ":=", "::", "]#", "[|", "{|", "|-", "|>", "|=", "|]", "|}", "||",
    "*/", "*>", "~-", "~>", "~~", "^=",
)
# fmt: on
# JetBrains Mono ligatures that are deliberately left out, to avoid visual
# ambiguity in common operators and punctuation (Ergonomic Mono's set).
EXCLUDED_LIGATURES = frozenset(
    ("&&", "~@", "\\/", ".?", "?:", "?=", "?.", "??", ";;", "/\\")
)
# Ligatures fitted to the height of a character's glyph. JetBrains Mono's `|`
# stands 0.1 em higher than Roboto Mono's, so `||` is fitted to Roboto Mono's
# own and `a || b` matches `a | b`. The bars are vertical, so their width is
# kept.
FITTED_LIGATURES = {"||": "|"}
# The empty glyph that takes the place of every character of a ligature but
# the last, whose glyph draws the whole sequence back over those cells.
LIGATURE_SPACER = "LIG"

# Roboto Mono has no Box Drawing or Block Elements, so text using them falls
# back to another font, whose cell rarely matches. JetBrains Mono supplies
# both blocks. Its versions are identical in every style, so one file serves.
BOX_DRAWING = range(0x2500, 0x2580)
BLOCK_ELEMENTS = range(0x2580, 0x25A0)
JETBRAINS_CHARACTERS = range(BOX_DRAWING.start, BLOCK_ELEMENTS.stop)


def split_style(style):
    """Return (weight, italic) for an upstream style name."""
    if style not in STYLES:
        raise ValueError("Unknown style: " + style)
    if style == "Italic":
        return "Regular", True
    return style.removesuffix("Italic"), style.endswith("Italic")


def upstream_font(roboto_dir, style):
    return (
        Path(roboto_dir)
        / "fonts"
        / "ttf"
        / (UPSTREAM_POSTSCRIPT_FAMILY + "-" + style + ".ttf")
    )


def jetbrains_font(jetbrains_dir, weight="Regular"):
    return Path(jetbrains_dir) / "fonts" / "ttf" / ("JetBrainsMono-" + weight + ".ttf")


def ligature_font(jetbrains_dir, style):
    """The JetBrains Mono style that supplies a style's ligatures."""
    return jetbrains_font(jetbrains_dir, JETBRAINS_WEIGHTS[split_style(style)[0]])


def ligature_glyph_name(names):
    """Ligature glyph name from its characters' glyph names, as JetBrains Mono's."""
    return "_".join(names) + ".liga"


def box_glyph_name(code):
    """Glyph name for a box drawing or block element character."""
    return f"uni{code:04X}"


def output_name(style):
    return POSTSCRIPT_FAMILY + "-" + style


def style_names(style, family=FAMILY, postscript_family=POSTSCRIPT_FAMILY):
    """Name IDs 1, 2, 4, 6, 16, 17 following upstream's Google Fonts scheme.

    Regular, Italic, Bold, and Bold Italic form the legacy four-style family.
    Other weights get their own legacy family plus typographic names.
    """
    weight, italic = split_style(style)
    names = {6: postscript_family + "-" + style}
    if weight in ("Regular", "Bold"):
        subfamily = {
            (False, False): "Regular",
            (False, True): "Italic",
            (True, False): "Bold",
            (True, True): "Bold Italic",
        }[weight == "Bold", italic]
        names.update({1: family, 2: subfamily, 4: family + " " + subfamily})
    else:
        typographic = weight + (" Italic" if italic else "")
        names.update(
            {
                1: family + " " + weight,
                2: "Italic" if italic else "Regular",
                4: family + " " + typographic,
                16: family,
                17: typographic,
            }
        )
    return names
