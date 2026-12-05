"""{ and }: flat vertical cuts, straighter strokes, and wider proportions."""

import math

from .base import Customization
from .outline import contour, replace_contours, single_contour
from .parens import _bracket_vertical_bounds, _measure_o, _realize


class FlatBraces(Customization):
    name = "flat-braces"
    summary = (
        "{ and }: flat vertical cuts, longer horizontal and vertical runs, "
        "fuller stroke weight, and wider proportions aligned with [], as in "
        "JetBrains Mono, Geist Mono, and DM Mono"
    )
    redraws = ("braceleft", "braceright")

    # Upright width: BASE * cell + STROKE_SHARE * O's vertical stroke. Gives
    # 0.59c in Thin, 0.66c in Regular (between DM Mono's 0.623c and JetBrains
    # Mono's 0.717c), and 0.71c in Bold (vs JetBrains Bold's 0.737c), fitting
    # cleanly inside the 1202-unit italic cell even in Bold Italic.
    WIDTH_BASE = 0.56
    WIDTH_STROKE = 0.65
    # Optical centering shift toward the nose side, as a fraction of the cell:
    # { has two arms on the right and one nose on the left, so shifting it
    # slightly left (as JetBrains Mono does by -0.017c) centers its visual mass.
    OFFSET = -0.01
    # Share of horizontal reach (width - stem) devoted to the middle nose; the
    # remaining 0.51 goes to the top and bottom arms.
    NOSE_SHARE = 0.49
    # Inner radius of the top/bottom bends and outer radius of the middle nose
    # bends, as fractions of the cell. Tighter than upstream's sprawling 0.24h
    # curves, leaving generous straight horizontal arms, straight nose runs,
    # and long straight vertical stems.
    ARM_INNER_RADIUS = 0.11
    NOSE_OUTER_RADIUS = 0.115
    # Cubic handle tension for the 90-degree bends (close to a circle's 0.552,
    # slightly squarer on the outer corners to match Roboto's O).
    OUTER_TENSION = 0.58
    INNER_TENSION = 0.56
    # Weight-proportional optical ink-trap factor for the inner middle crotch:
    # trap = 1 - CROTCH_TRAP * (h / cell). Keeps minimum bend thickness at
    # 0.94-0.96 of the horizontal stroke across every weight from Thin to Bold.
    CROTCH_TRAP = 1.2

    def redraw(self, font, style):
        """Draw { with flat vertical cuts and straighter geometry, mirrored for }.

        Upstream Roboto Mono's {} curves sweep across almost a quarter of the
        glyph height at each end with no flat horizontal arms, taper to 63% of
        the stem at ~79-degree sheared cuts, and stay narrow (0.54c in Bold,
        barely wider than Automata's []). Here, {} matches []'s top and bottom,
        uses O's vertical and horizontal strokes (naturally +3-4% vertically
        and +6-7% horizontally over [] for optical balance, and +40% thicker
        than upstream's tapered tips), and connects straight horizontal arms,
        straight vertical stems, and a straight middle nose through crisp
        quarter-ellipse corners and an optically balanced inner crotch.
        """
        cell = font["space"].width
        bottom, top = _bracket_vertical_bounds(font["bracketleft"])
        v, h, center = _measure_o(font["O"], style)
        if not (bottom < 0 < style.cap_height < top):
            raise ValueError("Expected bracketleft to span past baseline and cap")

        mid = (bottom + top) / 2
        width = self.WIDTH_BASE * cell + self.WIDTH_STROKE * v
        left = center + self.OFFSET * cell - width / 2
        right = left + width

        reach = width - v
        left_reach = reach * self.NOSE_SHARE
        right_reach = reach - left_reach
        stem_l = left + left_reach
        stem_r = stem_l + v

        # Top/bottom inner radius determines outer radius by adding the stroke
        # thicknesses, so outer and inner horizontal arms share the same
        # straight length.
        r_in_u = min(self.ARM_INNER_RADIUS * cell, right_reach * 0.48)
        r_in_v = max(r_in_u * (h / v), r_in_u * 0.88)
        r_out_u = r_in_u + v
        r_out_v = r_in_v + h

        r_mid_u = min(self.NOSE_OUTER_RADIUS * cell, left_reach * 0.52)
        r_mid_v = r_mid_u

        if not (
            left < stem_l - r_mid_u
            and stem_r + r_in_u < right
            and mid + h / 2 + r_mid_v < top - r_out_v
        ):
            raise ValueError("Expected straight arms, nose, and stems to fit in {}")

        # Inner middle crotch: offset ellipse around the middle-outer corner
        # center (stem_l - r_mid_u, mid + h/2 + r_mid_v), intersected with the
        # horizontal axis y = mid.
        trap = 1.0 - self.CROTCH_TRAP * (h / cell)
        semi_a = r_mid_u + v
        semi_b = r_mid_v + max(h * trap, h * 0.65)
        sin_t = -(r_mid_v + h / 2) / semi_b
        if not (-1.0 < sin_t < 0.0):
            raise ValueError("Expected inner crotch curve of {} to reach midpoint")
        cos_t = math.sqrt(1.0 - sin_t * sin_t)
        crotch_u = (stem_l - r_mid_u) + semi_a * cos_t
        phi = abs(math.asin(sin_t))
        kappa = (4.0 / 3.0) * math.tan(phi / 4.0)
        cy_m = mid + h / 2 + r_mid_v
        cp0 = (stem_r, cy_m)
        cp1 = (stem_r, cy_m - kappa * semi_b)
        cp3 = (crotch_u, mid)
        cp2 = (
            crotch_u + kappa * (-semi_a * sin_t),
            mid + kappa * (semi_b * cos_t),
        )

        k_out, k_in = self.OUTER_TENSION, self.INNER_TENSION
        to0, to3 = (stem_l, top - r_out_v), (stem_l + r_out_u, top)
        to1 = (stem_l, top - r_out_v + k_out * r_out_v)
        to2 = (stem_l + r_out_u - k_out * r_out_u, top)

        ti0, ti3 = (stem_r + r_in_u, top - h), (stem_r, top - h - r_in_v)
        ti1 = (stem_r + r_in_u - k_in * r_in_u, top - h)
        ti2 = (stem_r, top - h - r_in_v + k_in * r_in_v)

        mo0, mo3 = (stem_l - r_mid_u, mid + h / 2), (stem_l, mid + h / 2 + r_mid_v)
        mo1 = (stem_l - r_mid_u + k_in * r_mid_u, mid + h / 2)
        mo2 = (stem_l, mid + h / 2 + r_mid_v - k_in * r_mid_v)

        def flip_y(pt):
            return (pt[0], 2 * mid - pt[1])

        ops = [
            ("L", (left, mid - h / 2)),
            ("L", (left, mid + h / 2)),
            ("L", mo0),
            ("C", mo0, mo1, mo2, mo3),
            ("L", to0),
            ("C", to0, to1, to2, to3),
            ("L", (right, top)),
            ("L", (right, top - h)),
            ("L", ti0),
            ("C", ti0, ti1, ti2, ti3),
            ("L", cp0),
            ("C", cp0, cp1, cp2, cp3),
            ("C", flip_y(cp3), flip_y(cp2), flip_y(cp1), flip_y(cp0)),
            ("L", flip_y(ti3)),
            ("C", flip_y(ti3), flip_y(ti2), flip_y(ti1), flip_y(ti0)),
            ("L", (right, bottom + h)),
            ("L", (right, bottom)),
            ("L", flip_y(to3)),
            ("C", flip_y(to3), flip_y(to2), flip_y(to1), flip_y(to0)),
            ("L", flip_y(mo3)),
            ("C", flip_y(mo3), flip_y(mo2), flip_y(mo1), flip_y(mo0)),
        ]

        for name, mirror in (("braceleft", False), ("braceright", True)):
            glyph = font[name]
            if glyph.width != cell:
                raise ValueError(f"Expected {name} to share the cell width")
            original = single_contour(glyph)
            points = _realize(ops, style, center if mirror else None, splits=1)
            if (not mirror) != original.isClockwise():
                points.reverse()
            xs = [p.x for p in points if p.on_curve]
            if min(xs) < 0 or max(xs) > cell:
                raise ValueError(f"Expected {name} to stay within the cell")
            replace_contours(glyph, [contour(points, like=original)])
