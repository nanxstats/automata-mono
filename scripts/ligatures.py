"""Add JetBrains Mono's programming ligatures, fitted to the cell.

A ligature keeps one cell per character: calt replaces every character but
the last with an empty spacer glyph, and the last with the ligature glyph,
which draws the whole sequence back over the spacers' cells. JetBrains Mono
draws its ligatures that way for a cell 0.6 em wide, Roboto Mono's, so a
uniform scale fits them: y by the ratio of the ems, x to the cell. Italic
styles slant them about the math axis.
"""

from contextlib import closing

import fontforge
import psMat

from config import (
    FITTED_LIGATURES,
    LIGATURE_SPACER,
    LIGATURES,
    ligature_glyph_name,
)
from customizations.outline import mapped, replace_contours

FALLBACK_SCRIPTS = (("DFLT", ("dflt",)), ("latn", ("dflt",)))


def script_languages(font):
    """Script and language systems already used by the font's GSUB features.

    A language system does not inherit features from its script's default,
    so registering calt under any other system would hide Roboto's smcp there.
    """
    systems = {}
    for lookup in font.gsub_lookups:
        for _, scripts in font.getLookupInfo(lookup)[2]:
            for script, languages in scripts:
                systems.setdefault(script, set()).update(languages)
    if not systems:
        return FALLBACK_SCRIPTS
    return tuple(
        (script, tuple(sorted(languages)))
        for script, languages in sorted(systems.items())
    )


def character_names(font):
    return {glyph.unicode: glyph.glyphname for glyph in font.glyphs()}


def affine(matrix):
    """The point function (x, y) to (x, y) of a psMat transform."""
    xx, xy, yx, yy, dx, dy = matrix
    return lambda x, y: (xx * x + yx * y + dx, xy * x + yy * y + dy)


def donor_contours(donor, name, matrix=None):
    """(contour, transform) pairs for a donor glyph, with references resolved.

    JetBrains Mono builds ligatures such as `::` and `...` from its own glyphs.
    Pasting would link them to Roboto's glyphs of the same names, which
    JetBrains Mono's offsets do not fit.
    """
    glyph = donor[name]
    matrix = matrix or psMat.identity()
    result = [(contour, matrix) for contour in glyph.foreground]
    for reference, transform, *_ in glyph.references:
        result += donor_contours(donor, reference, psMat.compose(transform, matrix))
    return result


def fitted_contours(donor, name, transform):
    """A donor glyph's outline under `transform`, in whole units."""
    contours = []
    for source, matrix in donor_contours(donor, name):
        matrix = psMat.compose(matrix, transform)
        xx, xy, yx, yy = matrix[:4]
        if xx * yy - xy * yx <= 0:
            raise ValueError(f"{name}: transform would reverse contour direction")
        result = fontforge.contour()
        result.is_quadratic = source.is_quadratic
        for point in mapped(list(source), affine(matrix)):
            result += point
        result.closed = source.closed
        contours.append(result)
    return contours


def ligature_transforms(font, donor, style, glyphs, names):
    """The transform from each donor ligature to the font, for `glyphs`."""
    cell, donor_cell = font["space"].width, donor["space"].width
    scale = (cell / donor_cell, 0, 0, font.em / donor.em, 0, 0)
    slant = psMat.identity()
    if style.slant:
        # Slant about the math axis, as Roboto's italic operators are, so the
        # ligatures stay centered on the operators they replace.
        bottom, top = font["equal"].boundingBox()[1::2]
        axis = (bottom + top) / 2
        slant = (1, 0, style.slant, 1, -style.slant * axis, 0)
    transforms = {}
    for text, name in glyphs.items():
        transform = scale
        if text in FITTED_LIGATURES:
            bottom, top = (y * scale[3] for y in donor[name].boundingBox()[1::2])
            target = font[names[ord(FITTED_LIGATURES[text])]]
            target_bottom, target_top = target.boundingBox()[1::2]
            ratio = (target_top - target_bottom) / (top - bottom)
            fit = (1, 0, 0, ratio, 0, target_bottom - bottom * ratio)
            transform = psMat.compose(transform, fit)
        transforms[text] = tuple(psMat.compose(transform, slant))
    return transforms


def add_lookups(font, sequences, systems):
    """Register calt for (character glyph names, ligature glyph) pairs.

    Each ligature gets a chaining lookup, tried in the order given, that
    substitutes the whole sequence in one rule, so no character is left as a
    spacer if the ligature does not complete. Its single substitutions must
    exist first; the chaining lookups go in front of them.
    """
    previous = None

    def add_lookup(name, kind, features=()):
        nonlocal previous
        if previous is None:
            # Without a predecessor, FontForge puts the lookup first.
            font.addLookup(name, kind, (), features)
        else:
            font.addLookup(name, kind, (), features, previous)
        previous = name

    add_lookup("calt.spacer", "gsub_single")
    font.addLookupSubtable("calt.spacer", "calt.spacer.0")
    for name in sorted({name for names, _ in sequences for name in names[:-1]}):
        font[name].addPosSub("calt.spacer.0", LIGATURE_SPACER)
    for names, glyph in sequences:
        add_lookup("calt." + glyph, "gsub_single")
        font.addLookupSubtable("calt." + glyph, f"calt.{glyph}.0")
        font[names[-1]].addPosSub(f"calt.{glyph}.0", glyph)

    previous = None
    calt = (("calt", systems),)
    for names, glyph in sequences:
        first, last, rest = names[0], names[-1], " ".join(names[1:])
        spacers = " ".join(f"{name} @<calt.spacer>" for name in names[:-1])
        rules = (
            # Inside or at the start of a longer run, such as ==== or ->>>,
            # the sequence stays plain.
            f"{first} | {first} | {rest}",
            f"| {first} | {rest} {last}",
            f"| {spacers} {last} @<calt.{glyph}> |",
        )
        lookup = "calt.context." + glyph
        add_lookup(lookup, "gsub_contextchain", calt)
        subtable = None
        for index, rule in enumerate(rules):
            name = f"{lookup}.{index}"
            if subtable is None:
                font.addContextualSubtable(lookup, name, "glyph", rule)
            else:
                font.addContextualSubtable(lookup, name, "glyph", rule, subtable)
            subtable = name


def add_ligatures(font, donor_path, style):
    """Add every ligature in LIGATURES to `font`.

    Return the donor, the spacer, and each ligature's glyph and the transform
    from its donor outline, for the manifest.
    """
    systems = script_languages(font)
    names = character_names(font)
    sequences = [tuple(names[ord(char)] for char in text) for text in LIGATURES]
    glyphs = {
        text: ligature_glyph_name(sequence)
        for text, sequence in zip(LIGATURES, sequences, strict=True)
    }
    added = [LIGATURE_SPACER, *glyphs.values()]
    if any(name in font for name in added):
        raise ValueError("Upstream now has a ligature glyph name; revisit the names")
    cell = font["space"].width
    # Not font.layers, whose repeated use corrupts FontForge's memory.
    quadratic = font["space"].foreground.is_quadratic
    with closing(fontforge.open(str(donor_path))) as donor:
        donor_names = character_names(donor)
        for text, name in glyphs.items():
            donor_name = ligature_glyph_name(donor_names[ord(char)] for char in text)
            if donor_name != name:
                raise ValueError(f"{text!r}: the donor names its ligature {donor_name}")
            if name not in donor:
                raise ValueError(f"{donor.fontname} lacks the {text!r} ligature")
            if donor[name].width != donor["space"].width:
                raise ValueError(f"{name}: advance is not the donor's cell")
            if donor[name].foreground.is_quadratic != quadratic:
                raise ValueError("Donor and font use different curve types")
        transforms = ligature_transforms(font, donor, style, glyphs, names)
        spacer = font.createChar(-1, LIGATURE_SPACER)
        spacer.width = cell
        for text, name in glyphs.items():
            glyph = font.createChar(-1, name)
            replace_contours(glyph, fitted_contours(donor, name, transforms[text]))
            glyph.width = cell
    add_lookups(font, list(zip(sequences, glyphs.values(), strict=True)), systems)
    print(f"  Added {len(glyphs)} ligatures from {donor_path.name}")
    return {
        "source": str(donor_path),
        "spacer": LIGATURE_SPACER,
        "glyphs": glyphs,
        "transforms": transforms,
    }
