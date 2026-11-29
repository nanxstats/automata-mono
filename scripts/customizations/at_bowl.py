"""@: an upright bowl on a straight stem, arching over into a ring drawn from O."""

from dataclasses import dataclass, replace

import fontforge

from .base import Customization
from .geometry import bounds, rounded
from .outline import contour, implied, replace_contours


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


@dataclass(frozen=True)
class _Bowl:
    """d's bowl and stem, measured in upright coordinates."""

    outer: float  # the stem's outer edge
    inner: float  # the stem's inner edge, along the counter
    bowl: list  # from the stem, over the bowl and around it, to the crotch
    foot: _Point  # the inner corner of the foot
    counter: list


@dataclass(frozen=True)
class _Ring:
    """One of O's contours, measured in upright coordinates.

    `top` runs over the top from the right side to the left, and `bottom`
    from the bottom of the left side to the bottom of the contour. The
    straight sides end at `side` above and `foot` below.
    """

    top: list
    bottom: list
    box: tuple
    side: float
    foot: float


class UprightAt(Customization):
    name = "upright-at"
    summary = (
        "@: an upright bowl on a straight stem, which arches over into a ring "
        "drawn from O, centered on the lowercase, as in JetBrains Mono, DM Mono, "
        "and Google Sans Code"
    )
    redraws = ("at",)

    # Of the x-height: the bowl's height, centered on the lowercase as the
    # ring is. JetBrains Mono's bowl is 0.78 of its x-height in every
    # weight, Google Sans Code's 0.73, DM Mono's 0.69, and IBM Plex Mono's
    # 0.66.
    BOWL = 0.78
    # Of the counter's width: the gap between the ring's side and the bowl.
    # DM Mono's is 0.36, Google Sans Code's 0.36 to 0.41, IBM Plex Mono's
    # 0.48 to 0.63, Source Code Pro's 0.60, and JetBrains Mono's 0.69 to
    # 0.72.
    GAP = 0.5
    # Of the stroke: how close the bowl may come to the ring. It comes 1.07
    # strokes from the ring's side in Regular, 0.50 in Bold, and 0.49 in
    # Bold Italic, and over a stroke from its top and bottom.
    MIN_GAP = 0.4
    # Run over rise, in upright coordinates. Upstream, the long straight
    # edges of d's and m's stems and O's sides lean up to 0.023 off the
    # italic angle (O's counter in Medium Italic).
    UPRIGHT = 0.04

    def redraw(self, font, style):
        """Draw @ as a bowl on a stem, inside a ring that grows from the stem.

        Upstream, @ is a single-story a, slanted even in upright styles,
        whose tail curls out into a ring that sits on the baseline. Here,
        the stem is the ring's right side. It stands on a flat foot and
        holds d's bowl, round at the top and bottom where it meets the stem.
        Above the bowl, the ring is O's top half, over to its left side,
        which runs straight down beside the bowl. Below, it is O's lower
        left quarter, which runs flat into an upright cut under the stem's
        inner edge.

        @ crosses the cell three times, as m does, so the stem and the
        ring's sides are as thick as m's stems, and d's and O's other
        strokes thin by the same fraction. The ring keeps upstream's width
        and top, and hangs as far below the baseline as it rises above the
        x-height, centered on the lowercase. The bowl is BOWL of the
        x-height tall, centered there too, and the ring's sides run straight
        from its bottom to its top. Across, the gap between the ring and the
        bowl is GAP of the counter's width.
        """
        letter = _measure_d(font["d"], style)
        outer, inner = _measure_o(font["O"], style)
        stems = _stems(font["m"], style)
        weight = sum(stems) / len(stems)
        scale = weight / (letter.outer - letter.inner)
        glyph = font["at"]
        layer = glyph.foreground
        if glyph.references or len(layer) != 2:
            raise ValueError("Expected @ to be an outline and a counter")
        frames = [_frame(layer[i], style) for i in range(2)]
        outer_index = max(range(2), key=lambda i: _width(frames[i]))
        left, low, right, top = bounds([(p.u, p.v, p.on) for p in frames[outer_index]])
        bottom = style.x_height - top
        # Italics slant the ring about its middle, which moves down, so it
        # moves right to stay centered where upstream's is.
        shift = (low - bottom) / 2 * style.slant
        left, right = left + shift, right + shift
        floor = bottom + scale * (inner.box[1] - outer.box[1])
        ceiling = top - scale * (outer.box[3] - inner.box[3])
        stem = right - weight

        b_left, b_bottom, _, b_top = bounds([(p.u, p.v, p.on) for p in letter.bowl])
        c_left, c_bottom, _, c_top = bounds([(p.u, p.v, p.on) for p in letter.counter])
        side = scale * (c_left - b_left)
        gap = self.GAP / (1 + self.GAP) * (stem - (left + weight) - side)
        bowl_left = left + weight + gap
        lower = (1 - self.BOWL) / 2 * style.x_height
        upper = (1 + self.BOWL) / 2 * style.x_height
        if min(gap, lower - floor, ceiling - upper) < self.MIN_GAP * weight:
            raise ValueError("Expected the bowl of d to fit inside @")

        ring_top = _fit(
            outer.top,
            (outer.box[0], outer.side, outer.box[2], outer.box[3]),
            (left, upper, right, top),
        )
        ring_bottom = _fit(
            outer.bottom,
            (outer.box[0], outer.box[1], outer.box[2], outer.foot),
            (left, bottom, right, lower),
        )
        inside_top = _fit(
            inner.top,
            (inner.box[0], inner.side, inner.box[2], inner.box[3]),
            (left + weight, upper, stem, ceiling),
        )[::-1]
        inside_bottom = _fit(
            inner.bottom,
            (inner.box[0], inner.box[1], inner.box[2], inner.foot),
            (left + weight, floor, stem, lower),
        )[::-1]
        bowl = _fit(
            letter.bowl,
            (b_left, b_bottom, letter.inner, b_top),
            (bowl_left, lower, stem, upper),
        )
        counter = _fit(
            letter.counter,
            (c_left, c_bottom, letter.inner, c_top),
            (
                bowl_left + side,
                lower + scale * (c_bottom - b_bottom),
                stem,
                upper - scale * (b_top - c_top),
            ),
        )
        across = (stem - bowl_left) / (letter.inner - b_left)
        rise = (upper - lower) / (b_top - b_bottom)
        foot = _Point(
            stem + (letter.foot.u - letter.inner) * across,
            lower + (letter.foot.v - b_bottom) * rise,
            True,
        )
        if not (
            ring_bottom[-1].u < stem
            and inside_bottom[0].u < stem
            and lower < foot.v < bowl[0].v < upper
        ):
            raise ValueError("Expected the bowl of d to fit inside @")

        # Where the runs meet, the stem and the ring's sides stand upright,
        # and the ring's bottom runs level. Upstream's italics are a few
        # units off.
        bowl[0].u = stem
        for point, handle, u, v in (
            (ring_top[0], ring_top[1], right, upper),
            (ring_top[-1], ring_top[-2], left, upper),
            (ring_bottom[0], ring_bottom[1], left, lower),
            (inside_top[0], inside_top[1], left + weight, upper),
            (inside_top[-1], inside_top[-2], stem, upper),
            (inside_bottom[-1], inside_bottom[-2], left + weight, lower),
        ):
            if handle.on:
                raise ValueError("Expected O to curve into its straight sides")
            point.u, point.v, handle.u = u, v, u
        for point, handle, v in (
            (ring_bottom[-1], ring_bottom[-2], bottom),
            (inside_bottom[0], inside_bottom[1], floor),
        ):
            if handle.on:
                raise ValueError("Expected O to curve into its bottom")
            point.v, handle.v = v, v
        for run in (ring_top, ring_bottom, inside_bottom, inside_top, bowl):
            for point in (run[0], run[-1]):
                point.implied = False

        outline = (
            [_Point(right, foot.v, True)]
            + ring_top
            + ring_bottom
            + [_Point(stem, bottom, True), _Point(stem, floor, True)]
            + inside_bottom
            + inside_top
            + bowl
            + [foot]
        )
        originals = (layer[outer_index], layer[1 - outer_index])
        replace_contours(
            glyph,
            [
                contour(_place(outline, style), like=originals[0]),
                contour(_place(counter, style), like=originals[1]),
            ],
        )


def _measure_d(glyph, style):
    """d's stem, bowl, and counter.

    The outline climbs the stem's outer edge, turns across its top, and
    falls down its inner edge to where the bowl's top meets it. From there,
    it runs over the bowl, around it, and up to the crotch, then down to the
    foot, which is cut flat on the baseline. The counter runs straight along
    the stem between where the bowl's top and bottom meet it.
    """
    layer = glyph.foreground
    standing = [
        i for i in range(len(layer)) if any(p.on_curve and p.y == 0 for p in layer[i])
    ]
    if glyph.references or len(layer) != 2 or len(standing) != 1:
        raise ValueError("Expected d to be an outline and a counter")
    points = _frame(layer[standing[0]], style)
    count = len(points)

    def straight(first, second):
        return points[first].on and points[second].on

    edge = max(
        (i for i in range(count) if straight(i, (i + 1) % count)),
        key=lambda i: abs(points[(i + 1) % count].v - points[i].v),
    )
    foot, top = sorted((edge, (edge + 1) % count), key=lambda i: points[i].v)
    step = 1 if (foot + 1) % count == top else -1
    corner = (top + step) % count
    junction = (corner + step) % count
    foot_inner = (foot - step) % count
    crotch = (foot_inner - step) % count
    if not (
        points[foot].v == points[foot_inner].v == 0
        and points[top].v > style.x_height
        and _upright(points[foot], points[top])
        and straight(top, corner)
        and straight(corner, junction)
        and _upright(points[corner], points[junction])
        and straight(crotch, foot_inner)
        and straight(foot_inner, foot)
        and 0 < points[crotch].v < points[junction].v < style.x_height
    ):
        raise ValueError("Expected the bowl of d to hang from its stem above a foot")

    counter = _frame(layer[1 - standing[0]], style)
    hole = len(counter)
    side = max(
        (i for i in range(hole) if counter[i].on and counter[(i + 1) % hole].on),
        key=lambda i: abs(counter[(i + 1) % hole].v - counter[i].v),
    )
    a, b = counter[side], counter[(side + 1) % hole]
    inner = (a.u + b.u) / 2
    outer = (points[foot].u + points[top].u) / 2
    if not (_upright(a, b) and abs(inner - points[junction].u) < (outer - inner) / 4):
        raise ValueError("Expected the counter of d to run along its stem")

    bowl = [replace(points[junction])]
    index = junction
    while index != crotch:
        index = (index + step) % count
        bowl.append(replace(points[index]))
    return _Bowl(
        outer=outer,
        inner=inner,
        bowl=bowl,
        foot=replace(points[foot_inner]),
        counter=counter,
    )


def _measure_o(glyph, style):
    """O's outer contour and counter, each with a straight side on the left
    and the right.
    """
    layer = glyph.foreground
    if glyph.references or len(layer) != 2:
        raise ValueError("Expected O to be an outline and a counter")
    frames = [_frame(layer[i], style) for i in range(2)]
    outer_index = max(range(2), key=lambda i: _width(frames[i]))
    rings = []
    for points in (frames[outer_index], frames[1 - outer_index]):
        count = len(points)
        sides = [
            i
            for i in range(count)
            if points[i].on
            and points[(i + 1) % count].on
            and _upright(points[i], points[(i + 1) % count])
        ]
        if len(sides) != 2:
            raise ValueError("Expected O to have a straight side on each side")
        left, right = sorted(sides, key=lambda i: points[i].u)
        left_top, left_foot = sorted(
            (left, (left + 1) % count), key=lambda i: -points[i].v
        )
        right_top = max((right, (right + 1) % count), key=lambda i: points[i].v)
        summit = max(
            (i for i in range(count) if points[i].on), key=lambda i: points[i].v
        )
        nadir = min(
            (i for i in range(count) if points[i].on), key=lambda i: points[i].v
        )

        def run(first, last, avoid, points=points, count=count):
            for step in (1, -1):
                indices = [first]
                while indices[-1] != last:
                    indices.append((indices[-1] + step) % count)
                if avoid not in indices:
                    return [replace(points[i]) for i in indices]
            raise ValueError("Expected O to curve around between its sides")

        rings.append(
            _Ring(
                top=run(right_top, left_top, nadir),
                bottom=run(left_foot, nadir, summit),
                box=bounds([(p.u, p.v, p.on) for p in points]),
                side=(points[left_top].v + points[right_top].v) / 2,
                foot=points[left_foot].v,
            )
        )
    return rings


def _stems(glyph, style):
    """Widths of m's stems, between the long upright edges of its outline."""
    if glyph.references or len(glyph.foreground) != 1:
        raise ValueError("Expected m to be one contour")
    points = _frame(glyph.foreground[0], style)
    count = len(points)
    edges = sorted(
        (a.u + b.u) / 2
        for a, b in ((points[i], points[(i + 1) % count]) for i in range(count))
        if a.on and b.on and abs(b.v - a.v) > style.x_height / 2 and _upright(a, b)
    )
    if len(edges) != 6:
        raise ValueError("Expected m to stand on three straight stems")
    return [edges[i + 1] - edges[i] for i in (0, 2, 4)]


def _frame(outline, style):
    points = list(outline)
    return [
        _Point(style.upright(p.x, p.y), p.y, p.on_curve, flag)
        for p, flag in zip(points, implied(points), strict=True)
    ]


def _upright(a, b):
    return a.v != b.v and abs(b.u - a.u) <= UprightAt.UPRIGHT * abs(b.v - a.v)


def _width(points):
    return max(p.u for p in points) - min(p.u for p in points)


def _fit(run, source, target):
    """Copies of `run` stretched along each axis from the box `source`
    (u0, v0, u1, v1) onto the box `target`.
    """
    (u0, v0, u1, v1), (x0, y0, x1, y1) = source, target
    su, sv = (x1 - x0) / (u1 - u0), (y1 - y0) / (v1 - v0)
    return [
        replace(point, u=x0 + (point.u - u0) * su, v=y0 + (point.v - v0) * sv)
        for point in run
    ]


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
