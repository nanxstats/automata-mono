"""6 and 9: symmetric bowls drawn from o with a straight 60-degree stroke."""

import math
from dataclasses import dataclass, replace

import fontforge

from .base import Customization
from .geometry import Line, bounds, extent, lerp, quadratic, rounded, segments
from .outline import contour, implied, replace_contours, single_contour


@dataclass
class _Point:
    """A point in upright coordinates.

    `implied` marks an on-curve point midway between two handles, which
    TrueType leaves out; it stays midway between them when they move.
    """

    u: float
    v: float
    on: bool
    implied: bool = False


class OpenSixNine(Customization):
    name = "open-six-nine"
    summary = (
        "6 and 9: symmetric bowl drawn from o, with a straight stroke tangent "
        "to it, cut flat at the figure height and on the baseline, as in "
        "JetBrains Mono"
    )
    redraws = ("six", "nine")

    # Of the figure height: top of 6's bowl (excluding baseline overshoot).
    # Upstream Roboto Mono rises to 0.66 to 0.68, making the bowl taller than
    # JetBrains Mono's (0.62). At 0.60, with 6's upstream width, the counter
    # height-to-width ratio sits at 1.01 to 1.10 across all styles (1.08 in
    # Regular, 1.02 in Bold; JetBrains Mono is 1.06 and 1.05, Google Sans
    # Code 1.06).
    BOWL = 0.60
    # Degrees from the horizontal. JetBrains Mono's strokes lean 58 to 61
    # degrees, Google Sans Code's 48 to 53.
    ANGLE = 60
    # Tolerance on the bowl wall along the stroke's normal matching 7's leg
    # thickness (fraction of thickness). Across all styles, o's walls match
    # 7's leg within 0.15 of the leg thickness (within 2% in Regular and Bold).
    WALL_TOLERANCE = 0.2

    def redraw(self, font, style):
        """Draw 6 as a symmetric bowl from o with a straight 60-degree stroke,
        and 9 as 6 turned half a turn in the cell.

        Upstream, 6 and 9 have tall bowls (0.66 to 0.68 of the figure height)
        and asymmetric counters where the curved stroke leaves the side.
        Here, the bowl is fitted from o's outer contour and counter to
        upstream 6's width and BOWL of the figure height, keeping o's wall
        thicknesses and baseline overshoot, and centered horizontally in the
        figure box. A straight stroke at ANGLE leaves the outer bowl cleanly
        at its tangent, is as thick as 7's leg, and is cut flat at the figure
        height. Turning 6 half a turn about the center of the figure box
        (cell / 2, height / 2) produces 9, preserving italic slant, contour
        direction, and mirrored side bearings.
        """
        seven = font["seven"]
        thickness = self._leg(seven, style)
        height = seven.boundingBox()[3]

        o_outer_contour, o_inner_contour, _ = _contours(font["o"])
        o_outer, o_inner = (
            _frame(o_outer_contour, style),
            _frame(o_inner_contour, style),
        )
        six = font["six"]
        nine = font["nine"]
        cell = six.width
        if nine.width != cell:
            raise ValueError("Expected 6 and 9 to share the cell width")
        six_outer, six_inner, six_order = _contours(six)
        nine_outer, nine_inner, nine_order = _contours(nine)

        six_frame = _frame(six_outer, style)
        six_box = bounds([(p.u, p.v, p.on) for p in six_frame])
        bowl_width = six_box[2] - six_box[0]

        outer_box = bounds([(p.u, p.v, p.on) for p in o_outer])
        inner_box = bounds([(p.u, p.v, p.on) for p in o_inner])
        left_wall = inner_box[0] - outer_box[0]
        right_wall = outer_box[2] - inner_box[2]
        bottom_wall = inner_box[1] - outer_box[1]
        top_wall = outer_box[3] - inner_box[3]
        if not (
            left_wall > 0
            and right_wall > 0
            and bottom_wall > 0
            and top_wall > 0
            and outer_box[1] < 0
        ):
            raise ValueError("Expected o to be a closed bowl with baseline overshoot")

        center = style.upright(cell / 2, height / 2)
        left = center - bowl_width / 2
        right = center + bowl_width / 2
        bottom = outer_box[1]
        top = self.BOWL * height
        if not (
            left + left_wall < right - right_wall
            and bottom + bottom_wall < top - top_wall
        ):
            raise ValueError("Expected o's walls to fit inside the bowl of 6")

        bowl_outer = _fit(o_outer, outer_box, (left, bottom, right, top))
        bowl_inner = _fit(
            o_inner,
            inner_box,
            (
                left + left_wall,
                bottom + bottom_wall,
                right - right_wall,
                top - top_wall,
            ),
        )

        # Walk bowl_outer counter-clockwise in upright coordinates: down the
        # left side, around the bottom, up the right side, and over the top.
        if _signed_area(bowl_outer) < 0:
            bowl_outer.reverse()

        angle = math.radians(self.ANGLE)
        direction = (math.cos(angle), math.sin(angle))
        normal = (-direction[1], direction[0])  # up and to the left

        tan_seg, tan_t, out_ext = _tangent(bowl_outer, normal)
        in_ext = out_ext - thickness
        counter_ext = extent([(p.u, p.v, p.on) for p in bowl_inner], normal)
        if abs((out_ext - counter_ext) - thickness) > self.WALL_TOLERANCE * thickness:
            raise ValueError("Expected o's bowl wall to match the thickness of 7's leg")

        def line(distance):
            base = (normal[0] * distance, normal[1] * distance)
            return Line(base, (base[0] + direction[0], base[1] + direction[1]))

        def beyond_inner(point):
            return normal[0] * point[0] + normal[1] * point[1] - in_ext

        outer_line, inner_line = line(out_ext), line(in_ext)

        ring_segs = segments([(p.u, p.v, p.on) for p in bowl_outer])
        seg_count = len(ring_segs)
        start, control, end = ring_segs[tan_seg]
        p0, p2 = (
            (bowl_outer[start].u, bowl_outer[start].v),
            (
                bowl_outer[end].u,
                bowl_outer[end].v,
            ),
        )
        outline = []
        if control is None:
            tan_point = lerp(p0, p2, tan_t)
            outline.append(_Point(*tan_point, True))
            if tan_t < 1.0 - 1e-6:
                outline.append(replace(bowl_outer[end], implied=False))
        else:
            p1 = (bowl_outer[control].u, bowl_outer[control].v)
            tan_point = quadratic(p0, p1, p2, tan_t)
            outline.append(_Point(*tan_point, True))
            if tan_t < 1.0 - 1e-6:
                outline.append(_Point(*lerp(p1, p2, tan_t), False))
                # The handle before `end` moved closer to it, so it is no
                # longer midway between its neighboring handles.
                outline.append(replace(bowl_outer[end], implied=False))

        if not (
            left <= tan_point[0] < center and (bottom + top) / 2 < tan_point[1] < top
        ):
            raise ValueError("Expected the stroke of 6 to leave the bowl's upper left")

        crotch = None
        for offset in range(1, seg_count):
            s0, sc, s2 = ring_segs[(tan_seg + offset) % seg_count]
            q0 = (bowl_outer[s0].u, bowl_outer[s0].v)
            q2 = (bowl_outer[s2].u, bowl_outer[s2].v)
            if beyond_inner(q0) < 0 <= beyond_inner(q2):
                # The segment after `s0` is being cut, so `s0` cannot stay implied.
                outline[-1].implied = False
                if sc is None:
                    t = beyond_inner(q0) / (beyond_inner(q0) - beyond_inner(q2))
                    crotch = lerp(q0, q2, t)
                else:
                    q1 = (bowl_outer[sc].u, bowl_outer[sc].v)
                    t = (
                        1.0
                        if beyond_inner(q2) == 0
                        else inner_line.crossing(q0, q1, q2)
                    )
                    crotch = quadratic(q0, q1, q2, t)
                    if t > 1e-6:
                        outline.append(_Point(*lerp(q0, q1, t), False))
                outline.append(_Point(*crotch, True))
                break
            if sc is not None:
                outline.append(replace(bowl_outer[sc]))
            outline.append(replace(bowl_outer[s2]))

        if crotch is None or not (
            left < crotch[0] < right and (bottom + top) / 2 < crotch[1] < height
        ):
            raise ValueError("Expected the stroke of 6 to meet the bowl's top")

        top_inner = _Point(inner_line.x_at(height), height, True)
        top_outer = _Point(outer_line.x_at(height), height, True)
        if not (left < top_outer.u < top_inner.u <= right):
            raise ValueError("Expected the stroke of 6 to stay within the bowl's width")
        outline += [top_inner, top_outer]

        # `outline` is counter-clockwise; `bowl_inner` keeps `o`'s counter winding.
        six_outer_pts = _place(outline, style)
        if six_outer.isClockwise():
            six_outer_pts.reverse()
        six_inner_pts = _place(bowl_inner, style)
        if o_inner_contour.isClockwise() != six_inner.isClockwise():
            six_inner_pts.reverse()

        six_contours = [
            contour(six_outer_pts, like=six_outer),
            contour(six_inner_pts, like=six_inner),
        ]
        replace_contours(six, six_contours if six_order else six_contours[::-1])

        # Turn 6 half a turn about (cell / 2, height / 2) to build 9.
        # Half-turn preserves contour winding.
        nine_outer_pts = _turn_half(six_outer_pts, cell, height)
        if six_outer.isClockwise() != nine_outer.isClockwise():
            nine_outer_pts.reverse()
        nine_inner_pts = _turn_half(six_inner_pts, cell, height)
        if six_inner.isClockwise() != nine_inner.isClockwise():
            nine_inner_pts.reverse()

        nine_contours = [
            contour(nine_outer_pts, like=nine_outer),
            contour(nine_inner_pts, like=nine_inner),
        ]
        replace_contours(nine, nine_contours if nine_order else nine_contours[::-1])

    @staticmethod
    def _leg(glyph, style):
        """Thickness of 7's leg where it is cut flat at the baseline."""
        points = list(single_contour(glyph))
        count = len(points)

        def upright(index):
            return style.upright(points[index].x, points[index].y), points[index].y

        baseline = [i for i, p in enumerate(points) if p.on_curve and p.y == 0]
        if len(baseline) != 2 or (baseline[1] - baseline[0]) % count not in (
            1,
            count - 1,
        ):
            raise ValueError("Expected 7 to stand on a leg cut flat")
        left, right = sorted(baseline, key=lambda i: upright(i)[0])
        top = (left - (1 if (left + 1) % count == right else -1)) % count
        if not points[top].on_curve:
            raise ValueError("Expected the leg of 7 to have straight edges")
        return Line(upright(left), upright(top)).distance(upright(right))


def _contours(glyph):
    """Outer contour, counter, and whether the outer contour comes first."""
    name = glyph.glyphname
    layer = glyph.foreground
    if glyph.references or len(layer) != 2:
        raise ValueError(f"Expected {name} to be an outline and a counter")
    outer_index = max(range(2), key=lambda i: _width(layer[i]))
    outer, inner = layer[outer_index], layer[1 - outer_index]
    if inner.isClockwise() == outer.isClockwise():
        raise ValueError(f"Expected the counter of {name} inside its outline")
    return outer, inner, outer_index == 0


def _frame(outline, style):
    points = list(outline)
    return [
        _Point(style.upright(p.x, p.y), p.y, p.on_curve, flag)
        for p, flag in zip(points, implied(points), strict=True)
    ]


def _fit(points, source, target):
    """Copies of `points` stretched along each axis from `source` onto `target`."""
    (u0, v0, u1, v1), (x0, y0, x1, y1) = source, target
    su, sv = (x1 - x0) / (u1 - u0), (y1 - y0) / (v1 - v0)
    return [
        replace(point, u=x0 + (point.u - u0) * su, v=y0 + (point.v - v0) * sv)
        for point in points
    ]


def _tangent(points, normal):
    """Segment index, parameter t, and dot product where `points` reaches
    farthest along unit vector `normal`.
    """
    tuples = [(p.u, p.v, p.on) for p in points]

    def along(index):
        return normal[0] * tuples[index][0] + normal[1] * tuples[index][1]

    best_seg, best_t, best_val = 0, 0.0, -math.inf
    for seg_index, (start, control, end) in enumerate(segments(tuples)):
        a0, a2 = along(start), along(end)
        if a0 > best_val:
            best_seg, best_t, best_val = seg_index, 0.0, a0
        if a2 > best_val:
            best_seg, best_t, best_val = seg_index, 1.0, a2
        if control is not None:
            a1 = along(control)
            denominator = a0 - 2 * a1 + a2
            if denominator and 0 < (a0 - a1) / denominator < 1:
                t = (a0 - a1) / denominator
                val = (1 - t) ** 2 * a0 + 2 * t * (1 - t) * a1 + t**2 * a2
                if val > best_val:
                    best_seg, best_t, best_val = seg_index, t, val
    return best_seg, best_t, best_val


def _place(points, style):
    """fontforge points, slanted back and rounded.

    Implied points stay midway between the rounded handles.
    """
    result = [fontforge.point(*rounded(style.slanted(p.u, p.v)), p.on) for p in points]
    count = len(points)
    for index, point in enumerate(points):
        if point.implied:
            before, after = result[index - 1], result[(index + 1) % count]
            if before.on_curve or after.on_curve:
                raise ValueError("Expected an implied point between two handles")
            result[index] = fontforge.point(
                (before.x + after.x) / 2, (before.y + after.y) / 2, True
            )
    return result


def _turn_half(points, width, height):
    """Turn `points` half a turn about (width / 2, height / 2)."""
    return [
        fontforge.point(width - point.x, height - point.y, point.on_curve)
        for point in points
    ]


def _signed_area(points):
    on = [p for p in points if p.on]
    count = len(on)
    return (
        sum(
            on[i].u * on[(i + 1) % count].v - on[(i + 1) % count].u * on[i].v
            for i in range(count)
        )
        / 2
    )


def _width(outline):
    x_min, _, x_max, _ = outline.boundingBox()
    return x_max - x_min
