#!/usr/bin/env python3
"""Validate the built fonts against their upstream and donor fonts (run with uv).

Checks tables and metadata, that only declared glyphs differ from Roboto Mono,
JetBrains Mono ligature and box drawing outlines, and real HarfBuzz (and, on
macOS, CoreText) shaping with and without ligatures.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.filterPen import FilterPen
from fontTools.pens.perimeterPen import PerimeterPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.O_S_2f_2 import intersectUnicodeRanges

from config import (
    BLOCK_ELEMENTS,
    BOX_DRAWING,
    EXCLUDED_LIGATURES,
    FITTED_LIGATURES,
    JETBRAINS_CHARACTERS,
    JETBRAINS_FAMILY,
    LIGATURE_SPACER,
    LIGATURES,
    STYLES,
    UPSTREAM_FAMILY,
    UPSTREAM_POSTSCRIPT_FAMILY,
    URL,
    VENDOR_ID,
    VERSION,
    box_glyph_name,
    ligature_glyph_name,
    output_name,
    style_names,
    upstream_font,
)

# Script/language systems to shape in; None lets HarfBuzz guess from the text.
SYSTEMS = (
    (None, None),
    ("Latn", None),
    ("Cyrl", None),
    ("Grek", None),
    ("Latn", "ca"),
    ("Latn", "ro"),
    ("Latn", "tr"),
    ("Cyrl", "sr"),
)
SAMPLES = (
    "if (x, y; z) { return a[i] + b[j]; }",
    "yield: y_axis, fix(ij);",
    "**`example.json`**",
    "x`x",
    "```",
    "$HOME ${value} $100.00",
    # Combining sequences (e.g. y + dot below), Vietnamese, and Cyrillic letters
    # built from redrawn glyphs, including the tailed letters that keep the comma.
    "e\u0301 a\u0308 n\u0303 o\u0308 y\u0323 \u0456\u0308",
    "\u1ef5 \u0443 \u045e \u048a \u04c5",
)
BOX_NAMES = frozenset(box_glyph_name(code) for code in JETBRAINS_CHARACTERS)
# Lines that leave the cell through the top or bottom run past the line box, so
# that vertical lines still join when text is set looser than the font's own
# line height. They must join at least at this line height, in em.
JOINED_LINE_HEIGHT = 1.5
OS2_FIELDS = (
    "version",
    "xAvgCharWidth",
    "usWeightClass",
    "usWidthClass",
    "fsType",
    "fsSelection",
    "ySubscriptXSize",
    "ySubscriptYSize",
    "ySubscriptXOffset",
    "ySubscriptYOffset",
    "ySuperscriptXSize",
    "ySuperscriptYSize",
    "ySuperscriptXOffset",
    "ySuperscriptYOffset",
    "yStrikeoutSize",
    "yStrikeoutPosition",
    "sFamilyClass",
    "sTypoAscender",
    "sTypoDescender",
    "sTypoLineGap",
    "usWinAscent",
    "usWinDescent",
    "ulCodePageRange1",
    "ulCodePageRange2",
    "sxHeight",
    "sCapHeight",
    "usDefaultChar",
    "usBreakChar",
)


class ValidationError(AssertionError):
    pass


def require(condition, message):
    if not condition:
        raise ValidationError(message)


class Shaper:
    def __init__(self, path, shaper="ot"):
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.name = shaper

    def shape(self, text, features=None, script=None, language=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        if script:
            buffer.script = script
        if language:
            buffer.language = language
        hb.shape(self.font, buffer, features or {}, shapers=[self.name])
        names = [
            self.font.glyph_to_string(info.codepoint) for info in buffer.glyph_infos
        ]
        positions = [
            (p.x_advance, p.y_advance, p.x_offset, p.y_offset)
            for p in buffer.glyph_positions
        ]
        return names, positions


def outline(glyphs, name):
    """Decomposed contours, sorted: flattening a composite may reorder them."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    contours, current = [], []
    for operator, points in pen.value:
        current.append((operator, tuple(points)))
        if operator in ("closePath", "endPath"):
            contours.append(tuple(current))
            current = []
    return sorted(contours + ([tuple(current)] if current else []))


def bounds(glyphs, name, transform=None):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(TransformPen(pen, transform) if transform else pen)
    return pen.bounds


def area(glyphs, name, transform=None):
    pen = AreaPen(glyphs)
    glyphs[name].draw(TransformPen(pen, transform) if transform else pen)
    return abs(pen.value)


def ligature_glyphs(cmap):
    """Ligature text to glyph name, named from the characters' glyphs."""
    return {
        text: ligature_glyph_name(cmap[ord(char)] for char in text)
        for text in LIGATURES
    }


def validate_tables(font, upstream):
    difference = set(font.reader.keys()) ^ set(upstream.reader.keys())
    require(not difference, f"Table set differs from upstream: {sorted(difference)}")
    require(
        "ttfautohint" in font["name"].getDebugName(5),
        "Font is not hinted by ttfautohint",
    )
    head, source = font["head"], upstream["head"]
    for field in ("unitsPerEm", "flags", "macStyle", "lowestRecPPEM", "created"):
        require(
            getattr(head, field) == getattr(source, field),
            f"head.{field} differs from upstream",
        )
    require(
        abs(head.fontRevision - float(VERSION)) < 1e-4, "Incorrect head.fontRevision"
    )
    for field in OS2_FIELDS:
        require(
            getattr(font["OS/2"], field) == getattr(upstream["OS/2"], field),
            f"OS/2.{field} differs from upstream",
        )
    require(
        font["OS/2"].getUnicodeRanges()
        == upstream["OS/2"].getUnicodeRanges()
        | intersectUnicodeRanges(JETBRAINS_CHARACTERS),
        "OS/2 Unicode ranges are not upstream's plus box drawing",
    )
    require(
        font["OS/2"].panose.__dict__ == upstream["OS/2"].panose.__dict__,
        "OS/2 PANOSE differs",
    )
    require(font["OS/2"].achVendID == VENDOR_ID, "Incorrect vendor ID")
    for field in (
        "ascent",
        "descent",
        "lineGap",
        "caretSlopeRise",
        "caretSlopeRun",
        "caretOffset",
        "advanceWidthMax",
    ):
        require(
            getattr(font["hhea"], field) == getattr(upstream["hhea"], field),
            f"hhea.{field} differs from upstream",
        )
    for field in ("italicAngle", "underlinePosition", "underlineThickness"):
        require(
            getattr(font["post"], field) == getattr(upstream["post"], field),
            f"post.{field} differs from upstream",
        )
    require(font["post"].isFixedPitch == 1, "Not marked fixed pitch")
    glyf, hmtx = font["glyf"], font["hmtx"]
    ascent, descent = font["OS/2"].usWinAscent, font["OS/2"].usWinDescent
    # Box drawing lines run past the line box on purpose (see validate_box_drawing).
    overshooting = {box_glyph_name(code) for code in BOX_DRAWING}
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours:
            glyph.recalcBounds(glyf)
            require(
                hmtx[name][1] == glyph.xMin, "Left side bearing is not xMin: " + name
            )
            require(
                name in overshooting
                or (glyph.yMax <= ascent and glyph.yMin >= -descent),
                "Clipped by win metrics: " + name,
            )


def validate_names(font, style, upstream):
    records = {}
    for record in font["name"].names:
        require(
            (record.platformID, record.platEncID, record.langID) == (3, 1, 0x409),
            "Unexpected name record platform/language",
        )
        records[record.nameID] = record.toUnicode()
    upstream_records = {
        r.nameID: r.toUnicode() for r in upstream["name"].names if r.platformID == 3
    }
    # The naming scheme reproduces upstream's own names when given its family.
    styled = {
        key: value
        for key, value in upstream_records.items()
        if key in (1, 2, 4, 6, 16, 17)
    }
    require(
        style_names(style, UPSTREAM_FAMILY, UPSTREAM_POSTSCRIPT_FAMILY) == styled,
        "Naming scheme no longer matches upstream",
    )
    expected = style_names(style)
    for key in (1, 2, 4, 6, 16, 17):
        require(
            records.get(key) == expected.get(key),
            f"Incorrect name ID {key}: {records.get(key)!r}",
        )
    require(
        records[0].startswith(upstream_records[0]) and JETBRAINS_FAMILY in records[0],
        "Incorrect copyright",
    )
    require(
        records[3] == f"{VERSION};{VENDOR_ID};{output_name(style)}",
        "Incorrect unique ID",
    )
    require(
        records[5].startswith(f"Version {VERSION}; {UPSTREAM_FAMILY} ")
        and f"; {JETBRAINS_FAMILY} " in records[5],
        "Incorrect version string",
    )
    require(7 not in records, "Upstream trademark notice retained")
    require(records[11] == URL, "Incorrect vendor URL")


def validate_glyphs(font, upstream, manifest, cell):
    glyphs, source = font.getGlyphSet(), upstream.getGlyphSet()
    added = set(font.getGlyphOrder()) - set(upstream.getGlyphOrder())
    require(
        set(upstream.getGlyphOrder()) <= set(font.getGlyphOrder()),
        "Lost upstream glyphs",
    )
    expected = (
        BOX_NAMES | {LIGATURE_SPACER} | set(manifest["ligatures"]["glyphs"].values())
    )
    require(
        added - {".null"} == expected,
        f"New glyphs differ: unexpected {sorted(added - expected - {'.null'})[:5]}, "
        f"missing {sorted(expected - added)[:5]}",
    )
    upstream_cmap = upstream.getBestCmap()
    require(
        not upstream_cmap.keys() & set(JETBRAINS_CHARACTERS),
        "Upstream now maps box drawing characters",
    )
    boxes = {code: box_glyph_name(code) for code in JETBRAINS_CHARACTERS}
    require(
        font.getBestCmap() == upstream_cmap | boxes,
        "Character map is not upstream's plus box drawing",
    )
    require(
        all(glyphs[name].width == cell for name in font.getGlyphOrder()),
        "Non-monospace advance",
    )
    require(
        all(source[name].width == cell for name in upstream.getGlyphOrder()),
        "Upstream cell changed",
    )
    declared = {
        name for entry in manifest["customizations"] for name in entry["changed"]
    }
    preserved = {
        name for entry in manifest["customizations"] for name in entry["preserved"]
    }
    changed = {
        name
        for name in upstream.getGlyphOrder()
        if outline(glyphs, name) != outline(source, name)
    }
    require(
        changed == declared,
        "Changed glyphs differ from the manifest: "
        f"unexpected {sorted(changed - declared)}, "
        f"unchanged {sorted(declared - changed)}",
    )
    require(not changed & preserved, "Preserved glyphs changed")
    return changed


def validate_ligature_outlines(font, jetbrains, ligatures):
    """Ligature outlines are JetBrains Mono's, decomposed and fitted as recorded.

    The recorded transforms scale x to the cell and y by the ratio of the ems,
    or fit y to a glyph's height, then slant with the font.
    """
    glyphs, donor = font.getGlyphSet(), jetbrains.getGlyphSet()
    cmap = font.getBestCmap()
    x_scale = font["hmtx"]["space"][0] / jetbrains["hmtx"]["space"][0]
    em_scale = font["head"].unitsPerEm / jetbrains["head"].unitsPerEm
    slant = math.tan(math.radians(-font["post"].italicAngle))
    for text, name in ligatures["glyphs"].items():
        transform = xx, xy, yx, yy, _, _ = tuple(ligatures["transforms"][text])
        actual = bounds(glyphs, name)
        if text in FITTED_LIGATURES:
            target = bounds(glyphs, cmap[ord(FITTED_LIGATURES[text])])
            fitted = all(abs(actual[i] - target[i]) <= 1 for i in (1, 3))
        else:
            fitted = math.isclose(yy, em_scale)
        require(
            fitted
            and math.isclose(xx, x_scale)
            and xy == 0
            and math.isclose(yx, slant * yy, abs_tol=1e-9),
            f"Ligature not fitted to the cell: {text!r} ({name})",
        )
        require(
            all(
                abs(p - q) <= 1
                for p, q in zip(actual, bounds(donor, name, transform), strict=True)
            ),
            f"Ligature outline does not match {JETBRAINS_FAMILY}: {text!r} ({name})",
        )
        # Rounding each point to whole units moves an edge by at most half a unit.
        perimeter = PerimeterPen(glyphs)
        glyphs[name].draw(perimeter)
        require(
            abs(area(glyphs, name) - area(donor, name, transform))
            <= perimeter.value / 2,
            f"Ligature area does not match {JETBRAINS_FAMILY}: {text!r} ({name})",
        )


class ClampPen(FilterPen):
    """Clamp every point into a box, as the build does to block elements."""

    def __init__(self, out_pen, box):
        super().__init__(out_pen)
        self.box = box

    def clamp(self, points):
        x_min, y_min, x_max, y_max = self.box
        return [
            None
            if point is None
            else (min(max(point[0], x_min), x_max), min(max(point[1], y_min), y_max))
            for point in points
        ]

    def moveTo(self, point):
        self._outPen.moveTo(*self.clamp([point]))

    def lineTo(self, point):
        self._outPen.lineTo(*self.clamp([point]))

    def curveTo(self, *points):
        self._outPen.curveTo(*self.clamp(points))

    def qCurveTo(self, *points):
        self._outPen.qCurveTo(*self.clamp(points))


def rounded(recording):
    """A recording's points in whole font units, as the build stores them."""
    return [
        (
            operator,
            tuple(p if p is None else (round(p[0]), round(p[1])) for p in points),
        )
        for operator, points in recording.value
    ]


def validate_box_drawing(font, jetbrains, box_drawing):
    """Box drawing outlines are JetBrains Mono's, fitted as the manifest records."""
    glyphs, donor = font.getGlyphSet(), jetbrains.getGlyphSet()
    donor_cmap = jetbrains.getBestCmap()
    ascent, descent = font["OS/2"].usWinAscent, font["OS/2"].usWinDescent
    cell = font["hmtx"]["space"][0]
    box = (0, -descent, cell, ascent)
    transform = tuple(box_drawing["transform"])
    clamped = []
    for code in JETBRAINS_CHARACTERS:
        name = box_glyph_name(code)
        fitted, expected = RecordingPen(), RecordingPen()
        donor[donor_cmap[code]].draw(TransformPen(fitted, transform))
        target = ClampPen(expected, box) if code in BLOCK_ELEMENTS else expected
        fitted.replay(target)
        if rounded(expected) != rounded(fitted):
            clamped.append(name)
        expected_bounds, expected_area = BoundsPen(None), AreaPen()
        expected.replay(expected_bounds)
        expected.replay(expected_area)
        require(
            all(
                abs(p - q) <= 1
                for p, q in zip(
                    bounds(glyphs, name), expected_bounds.bounds, strict=True
                )
            ),
            f"Box drawing outline does not match JetBrains Mono: U+{code:04X}",
        )
        require(
            abs(area(glyphs, name) - abs(expected_area.value))
            <= 0.005 * area(glyphs, name),
            f"Box drawing area does not match JetBrains Mono: U+{code:04X}",
        )
    require(
        clamped == box_drawing["clamped"],
        f"Clamped block elements differ from the manifest: {clamped}",
    )
    for code in BLOCK_ELEMENTS:
        x_min, y_min, x_max, y_max = bounds(glyphs, box_glyph_name(code))
        require(
            x_min >= 0 and x_max <= cell and y_min >= -descent and y_max <= ascent,
            f"Block element leaves the cell: U+{code:04X}",
        )
    require(
        bounds(glyphs, box_glyph_name(0x2588)) == box,
        "Full block does not fill the cell",
    )
    _, bottom, _, top = bounds(glyphs, box_glyph_name(0x2502))
    require(
        top - ascent == -descent - bottom
        and top - bottom >= JOINED_LINE_HEIGHT * font["head"].unitsPerEm,
        f"Vertical lines do not join at line height {JOINED_LINE_HEIGHT}",
    )


def coretext_shaper(path):
    """A CoreText shaper on macOS, where apps may shape with it instead of HarfBuzz."""
    shaper = Shaper(path, "coretext")
    try:
        shaper.shape("a")
    except RuntimeError:
        return None
    return shaper


def validate_ligatures(shaper, ligatures, names, cell, script=None, language=None):
    where = f"{shaper.name} {script}/{language}"
    for text, ligature in ligatures.items():
        glyphs, positions = shaper.shape(text, script=script, language=language)
        require(
            glyphs == [LIGATURE_SPACER] * (len(text) - 1) + [ligature],
            f"Ligature failed for {text!r} ({where}): {glyphs}",
        )
        # As inside a table cell, e.g. `│ a -> b ┆`.
        boxed = shaper.shape(
            "\u2502" + text + "\u2506", script=script, language=language
        )
        require(
            boxed[0] == [names["\u2502"], *glyphs, names["\u2506"]],
            f"Box drawing changed the ligature {text!r} ({where})",
        )
        require(
            all(p == (cell, 0, 0, 0) for p in positions),
            f"Ligature changed spacing: {text!r}",
        )
        glyphs, _ = shaper.shape(text, {"calt": False}, script, language)
        require(
            glyphs == [names[char] for char in text],
            f"calt=0 did not disable {text!r} ({where})",
        )
    for text in sorted(EXCLUDED_LIGATURES):
        require(
            shaper.shape(text, script=script, language=language)[0]
            == [names[char] for char in text],
            f"Excluded ligature is active: {text!r} ({where})",
        )


def expected_ligatures(text, ligatures, names):
    """The glyphs calt should give `text`.

    Each ligature, in LIGATURES order, takes every occurrence from left to
    right that is not inside or at the start of a longer run of its first or
    last character.
    """
    glyphs = list(text)
    for sequence, ligature in ligatures.items():
        if sequence not in text:
            continue
        length, index = len(sequence), 0
        while index < len(glyphs):
            window = glyphs[index : index + length + 1]
            in_run = (index and glyphs[index - 1] == sequence[0]) or window == [
                *sequence,
                sequence[-1],
            ]
            if window[:length] == list(sequence) and not in_run:
                spacers = [LIGATURE_SPACER] * (length - 1)
                glyphs[index : index + length] = [*spacers, ligature]
                index += length
            else:
                index += 1
    return [names.get(glyph, glyph) for glyph in glyphs]


def overlapping_texts():
    """Every two ligatures in a row, and overlapped where one ends as the other
    starts: where their order decides the result."""
    texts = set()
    for first in LIGATURES:
        for second in LIGATURES:
            texts.add(first + second)
            for overlap in range(1, min(len(first), len(second))):
                if first[-overlap:] == second[:overlap]:
                    texts.add(first + second[overlap:])
    return sorted(texts)


def validate_precedence(shaper, expected):
    """Ligatures that meet or overlap resolve by length, then LIGATURES order.

    The expected glyphs never leave a spacer without its ligature, which would
    hide the characters it replaced.
    """
    for text, glyphs in expected.items():
        actual = shaper.shape(text)[0]
        require(
            actual == glyphs,
            f"Ligatures resolve {text!r} as {actual} ({shaper.name}), not {glyphs}",
        )


def validate_box_shaping(shaper, cell):
    """Every box drawing character shapes to its glyph in one cell, calt or not."""
    for features in ({}, {"calt": False}):
        for code in JETBRAINS_CHARACTERS:
            require(
                shaper.shape(chr(code), features)
                == ([box_glyph_name(code)], [(cell, 0, 0, 0)]),
                f"U+{code:04X} does not shape to its box drawing glyph"
                f" ({shaper.name}, {features})",
            )


def validate_shaping(shaper, reference, coretext, ligatures, cell, cmap):
    names = {chr(code): name for code, name in cmap.items()}
    names.update({chr(code): box_glyph_name(code) for code in JETBRAINS_CHARACTERS})
    plain = {"calt": False}
    expected = {
        text: expected_ligatures(text, ligatures, names) for text in overlapping_texts()
    }
    validate_precedence(shaper, expected)
    for script, language in SYSTEMS:
        validate_ligatures(shaper, ligatures, names, cell, script, language)
        smcp = shaper.shape("ai", {"smcp": True}, script, language)[0]
        require(
            smcp == ["A.smcp", "I.smcp"],
            f"smcp unavailable in {script}/{language}: {smcp}",
        )
    validate_box_shaping(shaper, cell)
    if coretext:
        validate_ligatures(coretext, ligatures, names, cell)
        validate_precedence(coretext, expected)
        validate_box_shaping(coretext, cell)
    # Without ligatures, every character and sample shapes exactly like Roboto Mono.
    corpus = [chr(code) for code in cmap if code >= 0x20] + list(SAMPLES)
    for text in corpus:
        for features in (plain, {"calt": False, "smcp": True}):
            require(
                shaper.shape(text, features) == reference.shape(text, features),
                f"Shaping differs from upstream with calt=0: {text!r}",
            )
    printable = "".join(chr(code) for code in range(0x20, 0x7F))
    for features in ({}, plain):
        glyphs, positions = shaper.shape(printable, features)
        require(
            ".notdef" not in glyphs and all(p == (cell, 0, 0, 0) for p in positions),
            "ASCII spacing changed",
        )


def validate_style(args, style):
    name = output_name(style)
    path = args.output_dir / (name + ".ttf")
    manifest = json.loads((args.build_dir / (name + ".json")).read_text())
    source_path = upstream_font(args.roboto_dir, style)
    font, upstream = TTFont(path), TTFont(source_path)
    cell = upstream["hmtx"]["space"][0]
    cmap = upstream.getBestCmap()
    ligatures = manifest["ligatures"]
    require(
        ligatures["glyphs"] == ligature_glyphs(cmap)
        and list(ligatures["glyphs"]) == list(LIGATURES)
        and ligatures["spacer"] == LIGATURE_SPACER,
        "Manifest ligatures differ from the expected set",
    )
    require(not EXCLUDED_LIGATURES & set(LIGATURES), "An excluded ligature is listed")
    require(
        [len(text) for text in LIGATURES]
        == sorted((len(text) for text in LIGATURES), reverse=True),
        "LIGATURES is not ordered longest first",
    )
    validate_tables(font, upstream)
    validate_names(font, style, upstream)
    changed = validate_glyphs(font, upstream, manifest, cell)
    validate_ligature_outlines(font, TTFont(ligatures["source"]), ligatures)
    box_drawing = manifest["box_drawing"]
    validate_box_drawing(font, TTFont(box_drawing["source"]), box_drawing)
    shaper = Shaper(path)
    coretext = coretext_shaper(path)
    validate_shaping(
        shaper, Shaper(source_path), coretext, ligatures["glyphs"], cell, cmap
    )
    customizations = ", ".join(entry["name"] for entry in manifest["customizations"])
    shapers = "HarfBuzz and CoreText" if coretext else "HarfBuzz"
    print(
        f"PASS {path.name}: {len(LIGATURES)} ligatures, "
        f"{len(EXCLUDED_LIGATURES)} exclusions, "
        f"{len(changed)} glyphs changed by {customizations}, "
        f"{len(JETBRAINS_CHARACTERS)} box drawing glyphs; shaped with {shapers}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roboto-dir", type=Path, default=Path("RobotoMono"))
    parser.add_argument("--build-dir", type=Path, default=Path("build"))
    parser.add_argument("--output-dir", type=Path, default=Path("fonts"))
    parser.add_argument(
        "--style", choices=STYLES, action="append", help="default: all styles"
    )
    args = parser.parse_args()
    failures = 0
    for style in args.style or STYLES:
        try:
            validate_style(args, style)
        except ValidationError as error:
            failures += 1
            print(f"FAIL {style}: {error}", file=sys.stderr)
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
