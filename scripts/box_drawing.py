"""Add JetBrains Mono's box drawing and block elements, fitted to the cell.

JetBrains Mono draws them for a cell 0.6 em wide and 1.32 em tall, Roboto
Mono's to within 0.1%, so scaling its cell onto Roboto Mono's fits them
without redrawing: x to the cell width, y to the line box between the Windows
descent and ascent. They stay upright in italic styles, so lines still join.
Block elements are clamped to the cell they fill: JetBrains Mono 2.304's
upper-left corner of U+259C juts 0.01 em into the previous cell.
"""

from contextlib import closing

import fontforge

from config import BLOCK_ELEMENTS, JETBRAINS_CHARACTERS, box_glyph_name
from customizations.outline import mapped, replace_contours

FULL_BLOCK = 0x2588


def line_box(font):
    """Bottom and top of the line box: the Windows descent and ascent."""
    if font.os2_winascent_add or font.os2_windescent_add:
        raise ValueError(font.fontname + ": Windows metrics are offsets")
    return -font.os2_windescent, font.os2_winascent


def fit(font, donor):
    """The (xx, xy, yx, yy, dx, dy) transform from the donor's cell to the font's."""
    (bottom, top), (donor_bottom, donor_top) = line_box(font), line_box(donor)
    x_scale = font["space"].width / donor["space"].width
    y_scale = (top - bottom) / (donor_top - donor_bottom)
    return (x_scale, 0, 0, y_scale, 0, bottom - donor_bottom * y_scale)


def donor_glyphs(donor, font):
    """The donor's glyph for every character, checked against what the fit assumes."""
    glyphs = {
        glyph.unicode: glyph
        for glyph in donor.glyphs()
        if glyph.unicode in JETBRAINS_CHARACTERS
    }
    missing = set(JETBRAINS_CHARACTERS) - glyphs.keys()
    if missing:
        raise ValueError(f"{donor.fontname} lacks {len(missing)} box drawing glyphs")
    cell = donor["space"].width
    # Not font.layers, whose repeated use corrupts FontForge's memory.
    quadratic = font["space"].foreground.is_quadratic
    for code, glyph in glyphs.items():
        if glyph.references or glyph.width != cell:
            raise ValueError(f"Unexpected donor glyph for U+{code:04X}")
        if glyph.foreground.is_quadratic != quadratic:
            raise ValueError("Donor and font use different curve types")
    # The fit maps the donor's cell onto the font's; the full block is that cell.
    xmin, ymin, xmax, ymax = glyphs[FULL_BLOCK].boundingBox()
    if (xmin, xmax) != (0, cell) or (ymin, ymax) != line_box(donor):
        raise ValueError(donor.fontname + ": full block does not fill the line box")
    return glyphs


def add_box_drawing(font, donor_path):
    """Add every box drawing and block element glyph to `font`.

    Return the donor, the transform applied to its outlines, the new glyph
    names, and the block elements that clamping changed, for the manifest.
    """
    mapped_codes = {glyph.unicode for glyph in font.glyphs()}
    names = [box_glyph_name(code) for code in JETBRAINS_CHARACTERS]
    if mapped_codes & set(JETBRAINS_CHARACTERS) or any(name in font for name in names):
        raise ValueError("Upstream now has box drawing glyphs; revisit the donor")
    cell, (bottom, top) = font["space"].width, line_box(font)
    clamped = []
    with closing(fontforge.open(str(donor_path))) as donor:
        sources = donor_glyphs(donor, font)
        transform = xx, _, _, yy, _, dy = fit(font, donor)

        def fitted(x, y):
            return x * xx, y * yy + dy

        def clamp(x, y):
            x, y = fitted(x, y)
            return min(max(x, 0), cell), min(max(y, bottom), top)

        for code, name in zip(JETBRAINS_CHARACTERS, names, strict=True):
            function = clamp if code in BLOCK_ELEMENTS else fitted
            contours = []
            for source in sources[code].foreground:
                points = mapped(list(source), function)
                if points != mapped(list(source), fitted):
                    clamped.append(name)
                result = fontforge.contour()
                result.is_quadratic = source.is_quadratic
                for point in points:
                    result += point
                result.closed = source.closed
                contours.append(result)
            glyph = font.createChar(code, name)
            replace_contours(glyph, contours)
            glyph.width = cell
    clamped = sorted(set(clamped))
    print(
        f"  Added {len(names)} box drawing glyphs from {donor_path.name}"
        + (f", clamped {', '.join(clamped)} to the cell" if clamped else "")
    )
    return {
        "source": str(donor_path),
        "transform": transform,
        "glyphs": names,
        "clamped": clamped,
    }
