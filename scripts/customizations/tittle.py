"""i and j: larger dots at a constant gap above the stem, shifted slightly left."""

from .base import Customization
from .geometry import bounds
from .outline import contour, mapped, replace_contours


class Tittles(Customization):
    name = "tittles"
    summary = (
        "Dots on i and j: larger, at a constant gap above the stem, "
        "slightly left of center"
    )
    # Glyphs that draw their own i/j dots, with dot counts. Accented forms
    # (í, ï, ĵ, ...) use the dotless letters with an accent and are unaffected.
    DOTS = {"i": 1, "j": 1, "iogonek": 1, "ij": 2}
    redraws = tuple(DOTS)
    inherits = ("uni0456", "uni0458", "uni1ECB")  # Cyrillic і ј, Vietnamese ị

    # Gap between the stem top and the dot, in em. Upstream ranges from 0.116
    # (Thin) down to 0.063 (Bold), so dots crowd the stem at small sizes in
    # the heavier weights. JetBrains Mono (about 0.10) and Fira Code (about
    # 0.13) hold the gap nearly constant and let heavier dots grow upward.
    # Every weight and every dotted glyph gets the same gap here.
    GAP = 0.11
    # Relative to their stems, Roboto's dots are the smallest among the
    # monospaced designs compared. Dot width over stem width in Regular is
    # 1.20, against 1.57 to 1.67 in JetBrains Mono, IBM Plex Mono, DM Mono,
    # and Source Code Pro; in Bold, 1.14 against 1.20 to 1.33. Scaling keeps
    # Roboto's own progression across weights.
    SCALE = 1.15
    # JetBrains Mono, DM Mono, and Source Code Pro center their dots about
    # 0.009 em left of the stem center. That compensates for the top serif
    # of i and the hook of j, which both pull the letter's mass to the left.
    # Upstream offsets range from 0 to 0.004 em.
    OFFSET = 0.009

    def redraw(self, font, style):
        gap = round(self.GAP * style.em)
        offset = self.OFFSET * style.em
        # Upstream RobotoMono-Medium's `i` dot has a 27.5-degree lower-right
        # kink from mismatched point layouts between the Regular and Bold
        # 18-point masters. `j` draws the same dot as a clean 12-point oval in
        # every weight and italic, so single-dot glyphs (i, j, iogonek) share
        # `j`'s clean dot outline while `ij` keeps its own narrower pair.
        _, j_dots = self._split(font["j"])
        if len(j_dots) != 1:
            raise ValueError("Expected 1 dot on j")
        j_dot = font["j"].foreground[j_dots[0]].dup()
        j_left, j_bottom, j_right, _ = _upright_bounds(j_dot, style)
        j_center = (j_left + j_right) / 2

        for name, count in self.DOTS.items():
            glyph = font[name]
            stem_top, dots = self._split(glyph)
            if len(dots) != count:
                raise ValueError(f"Expected {count} dot(s) on {name}")
            layer = glyph.foreground
            stems = self._stems(
                [layer[i] for i in range(len(layer)) if i not in dots],
                stem_top,
                style,
            )
            rebuilt = list(layer)
            for index in dots:
                dot = layer[index]
                left, bottom, right, _ = _upright_bounds(dot, style)
                center = (left + right) / 2
                stem = min(stems, key=lambda span: abs(sum(span) / 2 - center))
                if not stem[0] < center < stem[1]:
                    raise ValueError(f"Expected each dot of {name} above a stem")
                lift = stem_top + gap - bottom
                if abs(lift) > gap:
                    raise ValueError("Unexpected dot position on " + name)

                if count == 1:
                    source, src_center, src_bottom = j_dot, j_center, j_bottom
                else:
                    source, src_center, src_bottom = dot, center, bottom
                target_x = sum(stem) / 2 - offset
                target_y = stem_top + gap

                def placed(
                    x,
                    y,
                    sc=src_center,
                    sb=src_bottom,
                    tx=target_x,
                    ty=target_y,
                ):
                    u = style.upright(x, y)
                    return style.slanted(
                        tx + (u - sc) * self.SCALE,
                        ty + (y - sb) * self.SCALE,
                    )

                rebuilt[index] = contour(mapped(list(source), placed), like=dot)
            replace_contours(glyph, rebuilt)

    @staticmethod
    def _split(glyph):
        """Top of the letter body and indices of the contours above it (dots)."""
        if glyph.references:
            raise ValueError(
                f"Expected {glyph.glyphname} to be drawn without references"
            )
        layer = glyph.foreground
        body_top = min(contour.boundingBox()[3] for contour in layer)
        dots = [
            index
            for index, contour in enumerate(layer)
            if contour.boundingBox()[1] > body_top
        ]
        return max(
            layer[i].boundingBox()[3] for i in range(len(layer)) if i not in dots
        ), dots

    @staticmethod
    def _stems(body, stem_top, style):
        """Left and right edges of the stems, in upright coordinates.

        Measured on the straight part of the stem, between the bottom serif
        and the top serif or crossbar.
        """
        height = 0.6 * stem_top
        crossings = []
        for outline in body:
            points = [
                (style.upright(point.x, point.y), point.y)
                for point in outline
                if point.on_curve
            ]
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True):
                if (y1 - height) * (y2 - height) < 0:
                    crossings.append(x1 + (height - y1) * (x2 - x1) / (y2 - y1))
        crossings.sort()
        if not crossings or len(crossings) % 2:
            raise ValueError("Could not measure the stems")
        return list(zip(crossings[::2], crossings[1::2], strict=True))


def _upright_bounds(outline, style):
    return bounds([(style.upright(p.x, p.y), p.y, p.on_curve) for p in outline])
