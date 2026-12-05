"""( and ): flat vertical cuts, fuller strokes, and a wider curve."""

import math

import fontforge

from .base import Customization
from .geometry import bounds, cubic, cubic_to_quadratics, rounded
from .outline import contour, replace_contours, single_contour


class FlatParens(Customization):
    name = "flat-parens"
    summary = (
        "( and ): flat vertical cuts, fuller stroke weight matching [], and a "
        "wider curve aligned with the brackets, as in JetBrains Mono"
    )
    redraws = ("parenleft", "parenright")

    # Optical compensation over O's stroke thickness. As a single open curved
    # stroke, () reads slightly lighter than [] and letters at the same weight;
    # 1.04× O's vertical stroke gives 189 units in Regular (vs ['s 175 stem and
    # n's 185) and 296 in Bold (vs ['s 277 and n's 279), without tapering off
    # at the ends as upstream does (down to 119.5 in Regular and 159.4 in Bold).
    STROKE = 1.04
    # Fraction of the difference between vertical and horizontal stroke added
    # back at the vertical terminal cut, keeping Roboto's contrast in Bold
    # while leaving the tips solidly thicker than ['s arms (173 vs 152 Regular,
    # 252 vs 215 Bold).
    TIP_BLEND = 0.20
    # Vertical overshoot past []'s top and bottom, as a fraction of the em,
    # matching O's baseline overshoot and JetBrains Mono's 0.01 em overshoot
    # above [].
    OVERSHOOT = 0.01
    # Upright width: BASE * cell + STROKE_SHARE * stroke. Gives 0.44c in Thin,
    # 0.50c in Regular (matching JetBrains Mono's 0.500c), and 0.55c in Bold
    # (cleanly wider than Automata's ['s 0.526c).
    WIDTH_BASE = 0.415
    WIDTH_STROKE = 0.55
    # Horizontal shift toward the enclosed content, as a fraction of the cell:
    # ( shifts right, ) shifts left by the same amount, as in JetBrains Mono
    # (+0.043c to +0.058c).
    OFFSET = 0.035
    # Half of the straight vertical middle section, as a fraction of half-height
    # (JetBrains Mono uses 0.188; 0.14 keeps a smooth arc while anchoring the
    # vertical stem).
    STRAIGHT = 0.14
    # Degrees above horizontal where the upper arc enters the vertical cut
    # (JetBrains Mono uses 12.6 degrees).
    TIP_ANGLE = 14.0
    # Cubic handle fractions along the outer arc's vertical and horizontal runs.
    OUTER_V_HANDLE = 0.46
    OUTER_H_HANDLE = 0.50

    def redraw(self, font, style):
        """Draw ( with flat vertical cuts and mirror it for ).

        Upstream Roboto Mono tapers () sharply toward sheared ends (~70-71
        degrees, 65% of midpoint thickness in Regular and Bold) and hangs it
        far lower than []. Here, both halves run from a short vertical middle
        along a smooth cubic arc to flat vertical terminal cuts aligned to []
        (with OVERSHOOT), and the inner curve is solved in closed form as an
        exact elliptical-pen normal offset at the arc midpoint so the stroke
        never thins or bulges in any weight.
        """
        cell = font["space"].width
        br_bot, br_top = _bracket_vertical_bounds(font["bracketleft"])
        o_v, o_h, center = _measure_o(font["O"], style)
        if not (br_bot < 0 < style.cap_height < br_top):
            raise ValueError("Expected bracketleft to span past baseline and cap")

        v = o_v * self.STROKE
        h_o = o_h * self.STROKE
        tip_h = h_o + self.TIP_BLEND * (v - h_o)
        overshoot = round(self.OVERSHOOT * style.em)
        bottom, top = br_bot - overshoot, br_top + overshoot
        mid = (bottom + top) / 2
        half_h = (top - bottom) / 2
        straight = self.STRAIGHT * half_h
        width = self.WIDTH_BASE * cell + self.WIDTH_STROKE * v
        left = center + self.OFFSET * cell - width / 2
        right = left + width
        if not (left + v < right and top - tip_h > mid + straight):
            raise ValueError("Expected () stroke and curve to fit its box")

        dx_o = right - left
        dy_o = top - (mid + straight)
        rad = math.radians(self.TIP_ANGLE)
        cos_a, sin_a, tan_a = math.cos(rad), math.sin(rad), math.tan(rad)
        p0_o = (left, mid + straight)
        p3_o = (right, top)
        p1_o = (left, mid + straight + self.OUTER_V_HANDLE * dy_o)
        p2_o = (
            right - self.OUTER_H_HANDLE * dx_o,
            top - self.OUTER_H_HANDLE * dx_o * tan_a,
        )

        # Solve the inner cubic's two handle lengths (a, b) in closed form so
        # its midpoint lies at the exact inward elliptical normal offset of the
        # outer arc's midpoint.
        mid_pt, (tdx, tdy) = cubic(p0_o, p1_o, p2_o, p3_o, 0.5)
        t_len = math.hypot(tdx, tdy)
        nx, ny = tdy / t_len, -tdx / t_len
        d_mid = math.hypot(v * nx, (tip_h * cos_a) * ny)
        target = (mid_pt[0] + d_mid * nx, mid_pt[1] + d_mid * ny)

        q0 = (left + v, mid + straight)
        q3 = (right, top - tip_h)
        rx = (target[0] - (q0[0] + q3[0]) / 2) * (8.0 / 3.0)
        ry = (target[1] - (q0[1] + q3[1]) / 2) * (8.0 / 3.0)
        b = -rx / cos_a
        a = ry + b * sin_a
        if not (0 < a < (q3[1] - q0[1]) and 0 < b * cos_a < (q3[0] - q0[0])):
            raise ValueError("Expected smooth inner curve handles for ()")
        q1 = (q0[0], q0[1] + a)
        q2 = (q3[0] - b * cos_a, q3[1] - b * sin_a)

        def flip_y(pt):
            return (pt[0], 2 * mid - pt[1])

        ops = [
            ("L", (left, mid - straight)),
            ("L", p0_o),
            ("C", p0_o, p1_o, p2_o, p3_o),
            ("L", q3),
            ("C", q3, q2, q1, q0),
            ("L", (left + v, mid - straight)),
            ("C", flip_y(q0), flip_y(q1), flip_y(q2), flip_y(q3)),
            ("L", (right, bottom)),
            ("C", flip_y(p3_o), flip_y(p2_o), flip_y(p1_o), flip_y(p0_o)),
        ]

        for name, mirror in (("parenleft", False), ("parenright", True)):
            glyph = font[name]
            if glyph.width != cell:
                raise ValueError(f"Expected {name} to share the cell width")
            original = single_contour(glyph)
            points = _realize(ops, style, center if mirror else None, splits=2)
            # ops walks clockwise; mirroring reverses orientation, so match
            # original's direction explicitly before contour() verifies it.
            if (not mirror) != original.isClockwise():
                points.reverse()
            xs = [p.x for p in points if p.on_curve]
            if min(xs) < 0 or max(xs) > cell:
                raise ValueError(f"Expected {name} to stay within the cell")
            replace_contours(glyph, [contour(points, like=original)])


def _bracket_vertical_bounds(glyph):
    """Vertical (bottom, top) of bracketleft, asserting its 8-corner outline."""
    points = list(single_contour(glyph))
    levels = {}
    for point in points:
        if not point.on_curve:
            raise ValueError("Expected bracketleft to be drawn with straight edges")
        levels.setdefault(point.y, []).append(point)
    if (
        len(points) != 8
        or len(levels) != 4
        or any(len(pair) != 2 for pair in levels.values())
    ):
        raise ValueError("Expected bracketleft to be a stem with two arms")
    heights = sorted(levels)
    return heights[0], heights[-1]


def _measure_o(glyph, style):
    """O's upright (vertical stroke, horizontal stroke, horizontal center)."""
    layer = glyph.foreground
    if glyph.references or len(layer) != 2:
        raise ValueError("Expected O to be an outer contour and a counter")
    boxes = [
        bounds([(style.upright(p.x, p.y), p.y, p.on_curve) for p in outline])
        for outline in layer
    ]
    outer, inner = sorted(boxes, key=lambda box: -(box[2] - box[0]))
    left_wall = inner[0] - outer[0]
    right_wall = outer[2] - inner[2]
    bottom_wall = inner[1] - outer[1]
    top_wall = outer[3] - inner[3]
    if not (left_wall > 0 and right_wall > 0 and bottom_wall > 0 and top_wall > 0):
        raise ValueError("Expected O's counter to lie inside its outer contour")
    return (
        (left_wall + right_wall) / 2,
        (bottom_wall + top_wall) / 2,
        (outer[0] + outer[2]) / 2,
    )


def _realize(ops, style, mirror_center, splits):
    """Convert upright line/cubic ops into slanted FontForge points."""

    def transform(pt):
        u, v = pt
        return (2 * mirror_center - u, v) if mirror_center is not None else (u, v)

    def place(pt):
        return rounded(style.slanted(*transform(pt)))

    points = []
    for op in ops:
        if op[0] == "L":
            x, y = place(op[1])
            if not points or (points[-1].x, points[-1].y) != (x, y):
                points.append(fontforge.point(x, y, True))
        else:
            _, p0, p1, p2, p3 = op
            for q1, q2, end in cubic_to_quadratics(
                transform(p0), transform(p1), transform(p2), transform(p3), splits
            ):
                c1, c2 = (
                    rounded(style.slanted(*q1)),
                    rounded(style.slanted(*q2)),
                )
                mid = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2)
                e = rounded(style.slanted(*end))
                points.extend(
                    [
                        fontforge.point(c1[0], c1[1], False),
                        fontforge.point(mid[0], mid[1], True),
                        fontforge.point(c2[0], c2[1], False),
                        fontforge.point(e[0], e[1], True),
                    ]
                )
    if len(points) > 1 and (points[-1].x, points[-1].y) == (points[0].x, points[0].y):
        points.pop()
    return points
