#!/usr/bin/env python3
"""Render marketing specimen posters for Automata Mono (run with uv).

Writes PNGs to the output directory:
- specimen-1.png: hero character and ligature overview on a deep navy ground.
- specimen-2.png: weight/italic waterfall, programming ligatures, and before/after
  redrawn glyph comparisons against upstream Roboto Mono on warm paper.

Text is shaped with HarfBuzz and rasterized unhinted with FreeType.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

import freetype
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

from config import JETBRAINS_FAMILY, LIGATURES, WEIGHTS, output_name, upstream_font

WIDTH = 2048
MARGIN_X = 96
CONTENT_WIDTH = WIDTH - 2 * MARGIN_X

# Tailwind blue-950 (#162456, oklch(28.2% 0.091 267.935)) and warm paper (#f3f1ed).
INK = (0x16, 0x24, 0x56)
PAPER = (0xF3, 0xF1, 0xED)
SUPERSAMPLE = 4


def blend(foreground, background, alpha):
    """Linearly interpolate between two RGB colors."""
    return tuple(
        round(fg * alpha + bg * (1.0 - alpha))
        for fg, bg in zip(foreground, background, strict=True)
    )


INK_MUTED = blend(INK, PAPER, 0.36)
INK_SUBTLE = blend(INK, PAPER, 0.60)

HERO_HEIGHT = 1024
HERO_LINES = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
    "0123456789,.;:!?@#$%(){}[]",
    "<- -> => |> :: <= >= && ||",
)

WATERFALL_ROWS = (
    ("Thin", "ThinItalic", "Generator", "Projector"),
    ("Light", "LightItalic", "Algorithm", "Registers"),
    ("Regular", "Italic", "Interface", "Operators"),
    ("Medium", "MediumItalic", "Frequency", "Glyphsets"),
    ("Bold", "BoldItalic", "Quicksort", "Automaton"),
)

LIGATURE_DISPLAY_LINES = (
    "-> => != === <= >=",
    "|> <| <=> || /* */",
)
CODE_SNIPPET_LINES = (
    "const get = (i, j) => a[i] !== 0 ? fix(t, y) % 16 : 9;",
    'if (!err && n >= 0.96) Get(Query($id, "a@b.io") || 1);',
)

# 5x4 grid of upstream-vs-Automata glyph comparisons (all 20 customizations).
GLYPH_PAIRS = (
    ("a", "straight-a"),
    ("e", "flat-e"),
    ("r", "slab-r"),
    ("y", "straight-y"),
    ("g", "flat-hooks"),
    ("i", "tittles"),
    ("t", "taller-t"),
    ("G", "spur-g"),
    ("Q", "flat-tail-q"),
    ("0", "dotted-zero"),
    ("1", "footed-one"),
    ("6", "open-six-nine"),
    (";", "straight-comma"),
    ("?", "larger-dots"),
    ("@", "upright-at"),
    ("%", "full-percent-slash"),
    ("$", "full-currency-bars"),
    ("[", "longer-brackets"),
    ("(", "flat-parens"),
    ("{", "flat-braces"),
)


@dataclass(frozen=True)
class FontMetrics:
    """Design-unit metrics read directly from a TrueType font."""

    upm: int
    cell: int
    cap_height: int
    x_height: int
    ascent: int
    descent: int


class FontHandle:
    """Cached HarfBuzz, FreeType, and fontTools handles for one TTF."""

    def __init__(self, path):
        self.path = Path(path)
        self.hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(str(self.path))))
        self.ft_face = freetype.Face(str(self.path))
        with TTFont(self.path) as tt:
            self.metrics = FontMetrics(
                upm=tt["head"].unitsPerEm,
                cell=tt["hmtx"]["space"][0],
                cap_height=tt["OS/2"].sCapHeight,
                x_height=tt["OS/2"].sxHeight,
                ascent=tt["hhea"].ascent,
                descent=-tt["hhea"].descent,
            )

    def scale(self, size):
        return size / self.metrics.upm

    def cap_px(self, size):
        return self.metrics.cap_height * self.scale(size)

    def cell_px(self, size):
        return self.metrics.cell * self.scale(size)

    def size_for_cells(self, cells, target_width):
        """Return the font size whose monospace cells span target_width."""
        return target_width * self.metrics.upm / (cells * self.metrics.cell)

    def shape(self, text, features=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, features or {})
        return list(zip(buf.glyph_infos, buf.glyph_positions, strict=True))

    def measure(self, text, size, features=None):
        shaped = self.shape(text, features)
        scale = self.scale(size)
        return sum(pos.x_advance for _, pos in shaped) * scale

    def ink_bounds(self, text, size, features=None):
        """Return inked (left, top, right, bottom) relative to (0, baseline)."""
        shaped = self.shape(text, features)
        scale = self.scale(size)
        self.ft_face.set_char_size(0, round(size * 64), 72, 72)
        flags = freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING
        pen_x = 0.0
        left = top = float("inf")
        right = bottom = float("-inf")
        for info, pos in shaped:
            self.ft_face.load_glyph(info.codepoint, flags)
            bitmap = self.ft_face.glyph.bitmap
            if bitmap.width and bitmap.rows:
                gx0 = (
                    round(pen_x + pos.x_offset * scale) + self.ft_face.glyph.bitmap_left
                )
                gy0 = round(-pos.y_offset * scale) - self.ft_face.glyph.bitmap_top
                left = min(left, gx0)
                top = min(top, gy0)
                right = max(right, gx0 + bitmap.width)
                bottom = max(bottom, gy0 + bitmap.rows)
            pen_x += pos.x_advance * scale
        if left == float("inf"):
            return (0.0, 0.0, pen_x, 0.0)
        return (left, top, right, bottom)

    def draw(self, canvas, text, x, baseline_y, size, color, features=None):
        """Draw text with its left edge at x and baseline at baseline_y."""
        shaped = self.shape(text, features)
        scale = self.scale(size)
        self.ft_face.set_char_size(0, round(size * 64), 72, 72)
        flags = freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING
        pen_x = float(x)
        for info, pos in shaped:
            self.ft_face.load_glyph(info.codepoint, flags)
            bitmap = self.ft_face.glyph.bitmap
            if bitmap.width and bitmap.rows:
                mask = Image.frombytes(
                    "L",
                    (bitmap.width, bitmap.rows),
                    bytes(bitmap.buffer),
                    "raw",
                    "L",
                    bitmap.pitch,
                )
                gx = (
                    round(pen_x + pos.x_offset * scale) + self.ft_face.glyph.bitmap_left
                )
                gy = (
                    round(baseline_y - pos.y_offset * scale)
                    - self.ft_face.glyph.bitmap_top
                )
                canvas.paste(color, (gx, gy), mask)
            pen_x += pos.x_advance * scale
        return pen_x - x


class FontStore:
    """Lazy cache of Automata Mono and upstream Roboto Mono handles."""

    def __init__(self, fonts_dir, roboto_dir):
        self.fonts_dir = Path(fonts_dir)
        self.roboto_dir = Path(roboto_dir)
        self._cache = {}

    def automata(self, style):
        key = ("automata", style)
        if key not in self._cache:
            path = self.fonts_dir / (output_name(style) + ".ttf")
            if not path.is_file():
                raise FileNotFoundError(f"Missing Automata Mono font: {path}")
            self._cache[key] = FontHandle(path)
        return self._cache[key]

    def roboto(self, style):
        key = ("roboto", style)
        if key not in self._cache:
            path = upstream_font(self.roboto_dir, style)
            if not path.is_file():
                raise FileNotFoundError(
                    f"Missing upstream Roboto Mono font: {path} (run `make sources`)"
                )
            self._cache[key] = FontHandle(path)
        return self._cache[key]


def draw_rounded_rect(canvas, box, radius, fill=None, outline=None, width=0):
    """Draw an anti-aliased rounded rectangle using supersampled alpha masks."""
    x0, y0, x1, y1 = (round(v) for v in box)
    pad = max(4, round(width) + 2)
    w = (x1 - x0) + 2 * pad
    h = (y1 - y0) + 2 * pad
    s = SUPERSAMPLE
    inner = (pad * s, pad * s, (w - pad) * s, (h - pad) * s)
    if fill is not None:
        mask = Image.new("L", (w * s, h * s), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            inner, radius=round(radius * s), fill=255
        )
        mask = mask.resize((w, h), Image.Resampling.LANCZOS)
        canvas.paste(fill, (x0 - pad, y0 - pad), mask)
    if outline is not None and width > 0:
        mask = Image.new("L", (w * s, h * s), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            inner, radius=round(radius * s), outline=255, width=round(width * s)
        )
        mask = mask.resize((w, h), Image.Resampling.LANCZOS)
        canvas.paste(outline, (x0 - pad, y0 - pad), mask)


def draw_header(canvas, font, fg, top_y=64):
    """Draw the Swiss-style family title and cap-height accent bar."""
    size = 38.0
    cap = font.cap_px(size)
    baseline = top_y + cap
    title = "Automata Mono"
    title_w = font.draw(canvas, title, MARGIN_X, baseline, size, fg)
    bar_x0 = round(MARGIN_X + title_w + 30)
    bar_x1 = WIDTH - MARGIN_X
    bar_y0 = round(baseline - cap)
    bar_y1 = round(baseline)
    ImageDraw.Draw(canvas).rectangle((bar_x0, bar_y0, bar_x1, bar_y1), fill=fg)
    return bar_y1


def render_hero(store):
    """Render specimen-1.png: 2048x1024 character and ligature overview."""
    canvas = Image.new("RGB", (WIDTH, HERO_HEIGHT), INK)
    header_bottom = draw_header(canvas, store.automata("Medium"), PAPER, top_y=64)

    regular = store.automata("Regular")
    cells = len(HERO_LINES[0])
    assert all(len(line) == cells for line in HERO_LINES)
    size = regular.size_for_cells(cells, CONTENT_WIDTH)
    leading = round(size * 1.48)

    # Optically center the 4-line block in the space below the header bar using
    # actual ink bounds of the first and last rows.
    first_top = regular.ink_bounds(HERO_LINES[0], size, {"calt": False})[1]
    last_bottom = regular.ink_bounds(HERO_LINES[-1], size, {"calt": True})[3]
    block_height = (len(HERO_LINES) - 1) * leading + last_bottom - first_top
    top_area = header_bottom + 24
    bottom_area = HERO_HEIGHT - 48
    first_baseline = top_area + (bottom_area - top_area - block_height) / 2 - first_top

    for idx, line in enumerate(HERO_LINES):
        features = {"calt": idx == len(HERO_LINES) - 1}
        regular.draw(
            canvas,
            line,
            MARGIN_X,
            first_baseline + idx * leading,
            size,
            PAPER,
            features=features,
        )
    return canvas


def render_features(store):
    """Render specimen-2.png: styles, ligatures, and redrawn glyph comparisons."""
    medium = store.automata("Medium")
    regular = store.automata("Regular")
    roboto_medium = store.roboto("Medium")

    # Pre-calculate vertical geometry so the poster height fits cleanly.
    header_top = 64
    header_cap = medium.cap_px(38.0)
    header_bottom = header_top + header_cap

    # Section 1: 10 static styles waterfall.
    wf_size = 146.0
    wf_cap = regular.cap_px(wf_size)
    wf_leading = 172
    wf_first_baseline = header_bottom + 72 + wf_cap
    wf_bottom = wf_first_baseline + (len(WATERFALL_ROWS) - 1) * wf_leading

    # Section 2: Programming ligatures + code pill.
    lig_eyebrow_size = 30.0
    lig_eyebrow_baseline = wf_bottom + 180 + medium.cap_px(lig_eyebrow_size)
    lig_size = 138.0
    lig_cap = medium.cap_px(lig_size)
    lig_leading = 196
    lig_first_baseline = lig_eyebrow_baseline + 88 + lig_cap
    lig_display_bottom = (
        lig_first_baseline + (len(LIGATURE_DISPLAY_LINES) - 1) * lig_leading
    )

    code_box_top = round(lig_display_bottom + 104)
    code_box_height = 252
    code_box_bottom = code_box_top + code_box_height

    # Section 3: Redrawn glyphs 4x4 grid (Roboto Mono vs. Automata Mono).
    glyph_eyebrow_size = 30.0
    glyph_eyebrow_baseline = code_box_bottom + 172 + medium.cap_px(glyph_eyebrow_size)

    cols = 4
    rows = (len(GLYPH_PAIRS) + cols - 1) // cols
    glyph_size = 192.0
    glyph_cap = medium.cap_px(glyph_size)
    label_size = 24.0
    label_offset = 116
    row_pitch = 368
    glyph_first_baseline = glyph_eyebrow_baseline + 104 + glyph_cap
    glyph_last_label = glyph_first_baseline + (rows - 1) * row_pitch + label_offset

    total_height = round(glyph_last_label + 112)
    canvas = Image.new("RGB", (WIDTH, total_height), PAPER)

    # Top header bar.
    draw_header(canvas, medium, INK, top_y=header_top)

    # Draw Section 1: 10 static styles.
    weight_label_size = 38.0
    center_x = WIDTH / 2
    # Align the italic column's shared right ink edge flush with the page margin
    # so slanted capitals do not overhang the header bar.
    italic_overhang = max(
        store.automata(it_style).ink_bounds(right_word, wf_size)[2]
        - store.automata(it_style).measure(right_word, wf_size)
        for _, it_style, _, right_word in WATERFALL_ROWS
    )
    for idx, (upright_style, italic_style, left_word, right_word) in enumerate(
        WATERFALL_ROWS
    ):
        baseline = wf_first_baseline + idx * wf_leading
        up_font = store.automata(upright_style)
        it_font = store.automata(italic_style)

        up_font.draw(canvas, left_word, MARGIN_X, baseline, wf_size, INK)

        weight_text = str(WEIGHTS[upright_style])
        w_width = up_font.measure(weight_text, weight_label_size)
        w_cap = up_font.cap_px(weight_label_size)
        w_baseline = baseline - (wf_cap - w_cap) / 2
        up_font.draw(
            canvas,
            weight_text,
            center_x - w_width / 2,
            w_baseline,
            weight_label_size,
            INK,
        )

        right_w = it_font.measure(right_word, wf_size)
        it_font.draw(
            canvas,
            right_word,
            WIDTH - MARGIN_X - right_w - italic_overhang,
            baseline,
            wf_size,
            INK,
        )

    # Draw Section 2: Ligatures.
    medium.draw(
        canvas, "Ligatures", MARGIN_X, lig_eyebrow_baseline, lig_eyebrow_size, INK
    )
    lig_note = f"{len(LIGATURES)} {JETBRAINS_FAMILY} ligatures · calt"
    note_size = 26.0
    note_w = regular.measure(lig_note, note_size)
    regular.draw(
        canvas,
        lig_note,
        WIDTH - MARGIN_X - note_w,
        lig_eyebrow_baseline,
        note_size,
        INK_SUBTLE,
    )

    for idx, line in enumerate(LIGATURE_DISPLAY_LINES):
        line_w = medium.measure(line, lig_size, features={"calt": True})
        medium.draw(
            canvas,
            line,
            (WIDTH - line_w) / 2,
            lig_first_baseline + idx * lig_leading,
            lig_size,
            INK,
            features={"calt": True},
        )

    # Rounded code card echoing Scoutie's pill diagram.
    draw_rounded_rect(
        canvas,
        (MARGIN_X, code_box_top, WIDTH - MARGIN_X, code_box_bottom),
        radius=36,
        outline=INK,
        width=2.5,
    )

    # Crisp pill badge centered on the top edge of the code card.
    badge_text = "calt"
    badge_size = 24.0
    b_left, b_top, b_right, b_bottom = medium.ink_bounds(badge_text, badge_size)
    badge_w = (b_right - b_left) + 52
    badge_h = 46
    badge_x0 = center_x - badge_w / 2
    badge_y0 = code_box_top - badge_h / 2
    draw_rounded_rect(
        canvas,
        (badge_x0, badge_y0, badge_x0 + badge_w, badge_y0 + badge_h),
        radius=badge_h / 2,
        fill=INK,
    )
    medium.draw(
        canvas,
        badge_text,
        center_x - (b_left + b_right) / 2,
        code_box_top - (b_top + b_bottom) / 2,
        badge_size,
        PAPER,
    )

    code_size = 48.0
    code_leading = 78
    code_top = regular.ink_bounds(CODE_SNIPPET_LINES[0], code_size, {"calt": True})[1]
    code_bottom = regular.ink_bounds(CODE_SNIPPET_LINES[-1], code_size, {"calt": True})[
        3
    ]
    code_block_h = (len(CODE_SNIPPET_LINES) - 1) * code_leading + code_bottom - code_top
    clear_top = code_box_top + badge_h / 2
    code_first_baseline = (
        clear_top + (code_box_bottom - clear_top - code_block_h) / 2 - code_top
    )
    code_block_w = max(
        regular.measure(line, code_size, features={"calt": True})
        for line in CODE_SNIPPET_LINES
    )
    code_x = (WIDTH - code_block_w) / 2
    for idx, line in enumerate(CODE_SNIPPET_LINES):
        regular.draw(
            canvas,
            line,
            code_x,
            code_first_baseline + idx * code_leading,
            code_size,
            INK,
            features={"calt": True},
        )

    # Draw Section 3: Redrawn glyphs before/after grid.
    medium.draw(
        canvas, "Glyphs", MARGIN_X, glyph_eyebrow_baseline, glyph_eyebrow_size, INK
    )

    # Right-aligned two-tone legend: Roboto Mono -> Automata Mono.
    legend_size = 26.0
    part_before = "Roboto Mono"
    part_arrow = " -> "
    part_after = "Automata Mono"
    w_before = medium.measure(part_before, legend_size)
    w_arrow = regular.measure(part_arrow, legend_size, features={"calt": True})
    w_after = medium.measure(part_after, legend_size)
    legend_x = WIDTH - MARGIN_X - (w_before + w_arrow + w_after)
    medium.draw(
        canvas, part_before, legend_x, glyph_eyebrow_baseline, legend_size, INK_MUTED
    )
    regular.draw(
        canvas,
        part_arrow,
        legend_x + w_before,
        glyph_eyebrow_baseline,
        legend_size,
        INK_SUBTLE,
        features={"calt": True},
    )
    medium.draw(
        canvas,
        part_after,
        legend_x + w_before + w_arrow,
        glyph_eyebrow_baseline,
        legend_size,
        INK,
    )

    col_width = CONTENT_WIDTH / cols
    pair_ink_gap = 52.0
    for idx, (char, label) in enumerate(GLYPH_PAIRS):
        row_idx, col_idx = divmod(idx, cols)
        cell_center_x = MARGIN_X + (col_idx + 0.5) * col_width
        baseline = glyph_first_baseline + row_idx * row_pitch

        # Position each pair by its actual inked horizontal bounds so narrow
        # glyphs like ; and [ stay cohesive and centered over their labels,
        # while keeping both glyphs locked to the exact same baseline.
        l0, _, l1, _ = roboto_medium.ink_bounds(char, glyph_size)
        r0, _, r1, _ = medium.ink_bounds(char, glyph_size)
        pair_ink_w = (l1 - l0) + pair_ink_gap + (r1 - r0)
        ink_start_x = cell_center_x - pair_ink_w / 2
        left_pen_x = ink_start_x - l0
        right_pen_x = ink_start_x + (l1 - l0) + pair_ink_gap - r0

        roboto_medium.draw(canvas, char, left_pen_x, baseline, glyph_size, INK_MUTED)
        medium.draw(canvas, char, right_pen_x, baseline, glyph_size, INK)

        lw = regular.measure(label, label_size)
        regular.draw(
            canvas,
            label,
            cell_center_x - lw / 2,
            baseline + label_offset,
            label_size,
            INK,
        )

    return canvas


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--roboto-dir", type=Path, default=Path("RobotoMono"))
    parser.add_argument("--fonts-dir", type=Path, default=Path("fonts"))
    parser.add_argument("--output-dir", type=Path, default=Path("docs/assets/images"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    store = FontStore(args.fonts_dir, args.roboto_dir)
    specimens = {
        "specimen-1.png": render_hero(store),
        "specimen-2.png": render_features(store),
    }
    for name, image in specimens.items():
        path = args.output_dir / name
        image.save(path, optimize=True)
        print("Wrote " + str(path))


if __name__ == "__main__":
    main()
