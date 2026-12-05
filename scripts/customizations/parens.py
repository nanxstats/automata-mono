"""( and ): circular arcs cut flat at the brackets' top and bottom."""

import math

import fontforge

from .base import Customization
from .geometry import bounds, cubic_to_quadratics, rounded
from .outline import contour, replace_contours, single_contour


class FlatParens(Customization):
    name = "flat-parens"
    summary = (
        "( and ): circular arcs cut flat at the top and bottom of [], with a "
        "fuller stroke that thins only slightly toward the cuts, as in IBM "
        "Plex Mono, Geist Mono, and DM Mono"
    )
    redraws = ("parenleft", "parenright")

    # Optical compensation over O's vertical stroke at the middle: as a single
    # open curved stroke, () reads lighter than [] and letters at the same
    # weight (190 units in Regular against ['s 175 stem and n's 185).
    STROKE = 1.04
    # Angle above horizontal at which the outer edge meets the cut. IBM Plex
    # Mono, Geist Mono, Source Code Pro, and DM Mono end their nearly circular
    # arcs at 40 to 49 degrees. 48 keeps () as wide as theirs (0.47 of the
    # cell in Regular) and leaves Bold Italic room inside its cell.
    END_ANGLE = 48.0
    # Stroke thickness at the cuts as a fraction of the middle. DM Mono and
    # Source Code Pro keep 0.86 to 0.88, which makes the cuts blunt at this
    # weight; Geist Mono and upstream Roboto thin to 0.71, which reads light
    # beside [].
    TIP = 0.80
    # Horizontal shift toward the enclosed content, as a fraction of the cell:
    # ( shifts right and ) left, since the ink gathers in the middle of the
    # stroke, away from the content (IBM Plex Mono, Source Code Pro, and
    # JetBrains Mono shift 0.06 to 0.08 of the cell).
    OFFSET = 0.035
    # Largest arc, in degrees, drawn by one quadratic segment. 22.5 degrees
    # strays from the circle by less than 0.0002 of the radius.
    SEGMENT = 22.5

    def redraw(self, font, style):
        """Draw ( from two circular arcs and mirror it for ).

        Upstream Roboto Mono tapers () toward sheared ends and hangs it far
        below []. The outer edge here is a circular arc that meets flat cuts at
        []'s top and bottom at END_ANGLE, so the curve turns evenly all the way
        from the middle to the ends, without a straight run. The inner edge is
        a circle shifted toward the open side, which sets the stroke at the
        middle and at the cuts and thins it smoothly in between.
        """
        cell = font["space"].width
        bottom, top = _bracket_vertical_bounds(font["bracketleft"])
        o_v, _, center = _measure_o(font["O"], style)
        if not (bottom < 0 < style.cap_height < top):
            raise ValueError("Expected bracketleft to span past baseline and cap")

        mid = (bottom + top) / 2
        half = (top - bottom) / 2
        stroke = self.STROKE * o_v
        thin = stroke - self.TIP * stroke
        sweep = math.radians(90.0 - self.END_ANGLE)
        radius = half / math.sin(sweep)
        # With the inner circle shifted by `shift` and of radius `inner`, the
        # stroke at angle a from the middle of the outer circle is
        # hypot(radius * cos(a) + shift, radius * sin(a)) - inner. Setting it
        # to `stroke` at a = 0 and to TIP * stroke at a = sweep gives:
        sagitta = radius * (1 - math.cos(sweep))
        if not 0 <= thin < sagitta:
            raise ValueError("Expected () to thin less than its curve's depth")
        shift = thin * (2 * radius - thin) / (2 * (sagitta - thin))
        inner = radius + shift - stroke
        if not half < inner:
            raise ValueError("Expected the inner edge of () to reach the cuts")
        inner_sweep = math.asin(half / inner)

        outer_tip = radius * math.cos(sweep)
        inner_tip = shift - inner * math.cos(inner_sweep)
        width = inner_tip + radius
        left = center + self.OFFSET * cell - width / 2
        outer_center = (left + radius, mid)
        inner_center = (left + radius + shift, mid)

        ops = [("L", (outer_center[0] - outer_tip, bottom))]
        ops += _arc(outer_center, radius, -sweep, sweep, self.SEGMENT)
        ops.append(("L", (inner_center[0] - inner * math.cos(inner_sweep), top)))
        ops += _arc(inner_center, inner, inner_sweep, -inner_sweep, self.SEGMENT)

        for name, mirror in (("parenleft", False), ("parenright", True)):
            glyph = font[name]
            if glyph.width != cell:
                raise ValueError(f"Expected {name} to share the cell width")
            original = single_contour(glyph)
            points = _realize(ops, style, center if mirror else None, splits=1)
            # ops runs clockwise; mirroring reverses it, so match the original's
            # direction before contour() verifies it.
            if (not mirror) != original.isClockwise():
                points.reverse()
            xs = [p.x for p in points if p.on_curve]
            if min(xs) < 0 or max(xs) > cell:
                raise ValueError(f"Expected {name} to stay within the cell")
            replace_contours(glyph, [contour(points, like=original)])


def _arc(center, radius, start, end, segment):
    """Quadratic ops along the left side of a circle, from angle start to end.

    Angles run from the leftmost point, positive upward. Segments are equal,
    an even number of them so that the leftmost point, the extreme, is on the
    curve, and each control point sits where its ends' tangents meet.
    """
    count = 2 * math.ceil(abs(end - start) / 2 / math.radians(segment))
    step = (end - start) / count
    reach = radius / math.cos(step / 2)

    def at(angle, distance):
        return (
            center[0] - distance * math.cos(angle),
            center[1] + distance * math.sin(angle),
        )

    return [
        (
            "Q",
            at(start + (i + 0.5) * step, reach),
            at(start + (i + 1) * step, radius),
        )
        for i in range(count)
    ]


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
    """Convert upright ops into slanted FontForge points.

    Ops are ("L", end) lines, ("Q", control, end) quadratics, and
    ("C", start, control, control, end) cubics, which are split into
    quadratics `splits` times.
    """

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
        elif op[0] == "Q":
            for pt, on_curve in ((op[1], False), (op[2], True)):
                points.append(fontforge.point(*place(pt), on_curve))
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
