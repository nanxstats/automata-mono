"""e: a terminal cut flat like c's, instead of Roboto's sheared one."""

import math
from dataclasses import dataclass

import fontforge

from .base import Customization
from .geometry import Line, lerp, quadratic, rounded
from .outline import contour, implied, mapped, replace_contours, single_contour


@dataclass(frozen=True)
class _Terminal:
    """A terminal cut straight across, by index into `points`.

    `back` steps from the outer corner down the outer edge, away from the
    inner corner, and `-back` from the inner corner down the inner edge.
    """

    layer_index: int
    points: list
    back: int
    outer: int
    inner: int


class FlatTerminalE(Customization):
    name = "flat-e"
    summary = (
        "e: terminal turns upright into a flat cut as wide as c's, lower down, "
        "as in JetBrains Mono, Geist Mono, and DM Mono"
    )
    redraws = ("e", "eogonek")  # ę draws its own copy of the e outline
    inherits = (
        "eacute",  # é
        "ebreve",  # ĕ
        "ecaron",  # ě
        "ecircumflex",  # ê
        "edieresis",  # ë
        "edotaccent",  # ė
        "egrave",  # è
        "emacron",  # ē
        "uni1EB9",  # ẹ
        "uni1EBB",  # ẻ
        "uni1EBD",  # ẽ
        "uni1EBF",  # ế
        "uni1EC1",  # ề
        "uni1EC3",  # ể
        "uni1EC5",  # ễ
        "uni1EC7",  # ệ
        "uni0435",  # Cyrillic е
        "uni0450",  # Cyrillic ѐ
        "uni0451",  # Cyrillic ё
        "uni04D7",  # Cyrillic ӗ
    )

    # Of the height of c's lower cut. JetBrains Mono cuts e's terminal at
    # 0.75 to 0.78 of the height of its c's, Geist Mono at 0.82 to 0.83, and
    # DM Mono at 0.94 to 0.98.
    HEIGHT = 0.8
    # Degrees, in upright coordinates. Upstream, c's lower cut and the
    # bottoms of the bowls of c and e run level within 1.6 degrees, and
    # their edges rise at most 2.0 degrees on the way down to them.
    LEVEL = 3
    # Degrees, in upright coordinates. Upstream, c's edges leave its lower
    # cut leaning out up to 7.0 degrees past upright in italics (Bold
    # Italic), and 3.0 in upright styles.
    UPRIGHT = 8
    # Units. ę's ogonek joins the bowl's outer edge, which now passes up to
    # 13 units (Thin Italic) above upstream's there.
    JOIN = 16

    def redraw(self, font, style):
        """Turn the terminal upright into a flat cut, drawn with c's curves.

        Upstream, e's outer and inner edges curve up from the bottom of the
        bowl and stop, still leaning, at a cut square to the stroke. c's
        edges curve up from the bottom of its bowl until they run upright,
        into a flat cut. Here, each of e's edges is replaced, from the
        bottom of the bowl, by c's matching edge, stretched to end at e's
        new cut: at HEIGHT of c's, as wide as c's, and with its outer corner
        where upstream's terminal reaches furthest.
        """
        height, width, c_outer, c_inner = self._c_terminal(font["c"], style)
        height = round(self.HEIGHT * height)

        e = font["e"]
        terminal = self._terminal(e, style)
        points, back = terminal.points, terminal.back
        frame = [_upright(point, style) for point in points]
        bottom = self._bottom(frame, terminal.outer, back, "e")
        inner_bottom = self._bottom(frame, terminal.inner, -back, "e")
        reach = frame[terminal.outer][0]
        corners = (reach, height), (reach - width, height)
        for start, (u, v) in zip((bottom, inner_bottom), corners, strict=True):
            if not (frame[start][0] < u and frame[start][1] < v):
                raise ValueError("Expected the new terminal of e to rise from its bowl")

        count = len(points)
        outer = _smooth(
            _fit(c_outer, frame[bottom], corners[0], style),
            points[(bottom + back) % count],
            style,
        )
        inner = _smooth(
            _fit(c_inner[::-1], frame[inner_bottom], corners[1], style),
            points[(inner_bottom - back) % count],
            style,
        )[::-1]
        shared = [(p.x, p.y) for p in _run(points, terminal.inner, inner_bottom, -back)]
        self._replace(
            e,
            terminal,
            _run(points, inner_bottom, bottom, -back) + outer[1:] + inner[:-1],
        )
        self._redraw_ogonek(
            font["eogonek"], style, points[terminal.outer], shared, outer, inner
        )

    def _c_terminal(self, glyph, style):
        """c's lower cut: its height and width, and the runs of points from
        the bottom of the outer edge up to it and from it down to the bottom
        of the inner edge.
        """
        points = list(single_contour(glyph))
        count = len(points)
        frame = [_upright(point, style) for point in points]
        cuts = [
            i
            for i in range(count)
            if points[i].on_curve
            and points[(i + 1) % count].on_curve
            and max(frame[i][1], frame[(i + 1) % count][1]) < style.x_height / 2
            and _level(frame[i], frame[(i + 1) % count], self.LEVEL)
        ]
        if len(cuts) != 1:
            raise ValueError("Expected c to have one lower terminal, cut flat")
        outer, inner = sorted(
            (cuts[0], (cuts[0] + 1) % count), key=lambda i: -frame[i][0]
        )
        back = 1 if (inner + 1) % count == outer else -1
        bottom = self._bottom(frame, outer, back, "c")
        inner_bottom = self._bottom(frame, inner, -back, "c")
        return (
            (frame[outer][1] + frame[inner][1]) / 2,
            frame[outer][0] - frame[inner][0],
            _run(points, bottom, outer, -back),
            _run(points, inner, inner_bottom, -back),
        )

    def _terminal(self, glyph, style):
        """The cut: the one straight edge between the baseline and half the
        x-height, right of the middle, that runs neither level nor upright.
        """
        name = glyph.glyphname
        if glyph.references:
            raise ValueError(f"Expected {name} to be drawn without references")
        layer = glyph.foreground
        found = []
        for index in range(len(layer)):
            points = list(layer[index])
            count = len(points)
            frame = [_upright(point, style) for point in points]
            for i in range(count):
                j = (i + 1) % count
                (u0, v0, _), (u1, v1, _) = frame[i], frame[j]
                if (
                    points[i].on_curve
                    and points[j].on_curve
                    and min(v0, v1) > 0
                    and max(v0, v1) < style.x_height / 2
                    and min(u0, u1) > glyph.width / 2
                    and not _level((u0, v0), (u1, v1), self.LEVEL)
                    and not _level((v0, u0), (v1, u1), self.LEVEL)
                ):
                    found.append((index, points, frame, i, j))
        if len(found) != 1:
            raise ValueError(f"Expected {name} to have one sheared terminal")
        index, points, frame, i, j = found[0]
        outer, inner = (i, j) if frame[i][1] < frame[j][1] else (j, i)
        if not frame[outer][0] > frame[inner][0]:
            raise ValueError(f"Expected the terminal of {name} to be cut square")
        back = 1 if (inner + 1) % len(points) == outer else -1
        return _Terminal(index, points, back, outer, inner)

    def _bottom(self, frame, start, step, name):
        """The bottom of the bowl below a corner of the cut.

        From `start`, the edge runs down and back, between upright and
        level, to the first on-curve point beyond which it goes no lower.
        There it must run level, between two handles.
        """
        count = len(frame)
        index = start
        for _ in range(count):
            following = (index + step) % count
            du = frame[following][0] - frame[index][0]
            dv = frame[following][1] - frame[index][1]
            if not (
                (du < 0 or dv < 0)
                and du <= -dv * math.tan(math.radians(self.UPRIGHT))
                and dv <= -du * math.tan(math.radians(self.LEVEL))
            ):
                break
            index = following
            beyond = frame[(index + step) % count]
            if frame[index][2] and beyond[1] >= frame[index][1]:
                before = frame[(index - step) % count]
                if before[2] or beyond[2] or not _level(before, beyond, self.LEVEL):
                    break
                return index
        raise ValueError(f"Expected the terminal of {name} to curve up from its bowl")

    def _redraw_ogonek(self, glyph, style, tip, shared, outer, inner):
        """Give ę e's new terminal.

        ę is drawn with e's terminal and inner edge, but its ogonek joins
        the outer edge partway up, at a corner. The new outer edge is cut
        there, at the same upright x, and the end of the ogonek's edge, up
        to its last handle, moves up or down to meet it.
        """
        name = glyph.glyphname
        terminal = self._terminal(glyph, style)
        points, back = terminal.points, terminal.back
        count = len(points)
        frame = [_upright(point, style) for point in points]
        inner_bottom = self._bottom(frame, terminal.inner, -back, name)
        own = [(p.x, p.y) for p in _run(points, terminal.inner, inner_bottom, -back)]
        corner = points[terminal.outer]
        if own != shared or (corner.x, corner.y) != (tip.x, tip.y):
            raise ValueError(f"Expected {name} to share the terminal of e")

        flags = implied(points)
        join = (terminal.outer + back) % count
        while not points[join].on_curve or flags[join]:
            join = (join + back) % count
        handle = (join + back) % count
        if points[handle].on_curve:
            raise ValueError(f"Expected the ogonek of {name} to curve into the bowl")

        point, control, rest = _cut(outer, frame[join][0], style)
        shift = point[1] - points[join].y
        if abs(shift) > self.JOIN:
            raise ValueError(f"Expected the ogonek of {name} to join the bowl")

        def raised(index):
            u, v, on_curve = frame[index]
            return fontforge.point(*rounded(style.slanted(u, v + shift)), on_curve)

        kept = _run(points, inner_bottom, handle, -back)
        kept[-1] = raised(handle)
        if flags[(handle + back) % count]:
            before, after = kept[-3], kept[-1]
            kept[-2] = fontforge.point(
                (before.x + after.x) / 2, (before.y + after.y) / 2, True
            )
        new = [fontforge.point(*point, True)]
        if control is not None:
            new.append(fontforge.point(*control, False))
        self._replace(glyph, terminal, kept + new + rest + inner[:-1])

    @staticmethod
    def _replace(glyph, terminal, outline):
        """Replace the terminal's contour with `outline`, listed by -back."""
        layer = glyph.foreground
        if terminal.back > 0:
            outline.reverse()
        new = contour(outline, like=layer[terminal.layer_index])
        replace_contours(
            glyph,
            [new if i == terminal.layer_index else layer[i] for i in range(len(layer))],
        )


def _upright(point, style):
    return style.upright(point.x, point.y), point.y, point.on_curve


def _level(a, b, degrees):
    """Whether the line from a to b runs within `degrees` of level."""
    return abs(b[1] - a[1]) <= abs(b[0] - a[0]) * math.tan(math.radians(degrees))


def _run(points, first, last, step):
    """Points from index `first` to index `last`, both included, by `step`."""
    count = len(points)
    result = [points[first]]
    index = first
    while index != last:
        index = (index + step) % count
        result.append(points[index])
    return result


def _fit(run, start, end, style):
    """`run` stretched, in upright coordinates, from `start` to `end`.

    Stretching along the axes keeps a run that starts level and ends
    upright doing so.
    """
    (u0, v0, _), (u1, v1, _) = _upright(run[0], style), _upright(run[-1], style)
    su, sv = (end[0] - start[0]) / (u1 - u0), (end[1] - start[1]) / (v1 - v0)

    def stretched(x, y):
        u = style.upright(x, y)
        return style.slanted(start[0] + (u - u0) * su, start[1] + (y - v0) * sv)

    return mapped(run, stretched)


def _smooth(run, beyond, style):
    """`run` with its first handle moved onto the tangent from `beyond`, the
    handle on the other side of its first point, through that point.
    """
    flags = implied(run)
    first, handle = _upright(run[0], style), _upright(run[1], style)
    other = _upright(beyond, style)
    if run[1].on_curve or beyond.on_curve:
        raise ValueError("Expected the bowl to curve through its bottom")
    slope = (first[1] - other[1]) / (first[0] - other[0])
    v = first[1] + (handle[0] - first[0]) * slope
    result = list(run)
    result[1] = fontforge.point(*rounded(style.slanted(handle[0], v)), False)
    if flags[2]:
        before, after = result[1], result[3]
        result[2] = fontforge.point(
            (before.x + after.x) / 2, (before.y + after.y) / 2, True
        )
    return result


def _cut(run, u, style):
    """Where `run`, rising from left to right, crosses upright x `u`.

    Returns the point there and the handle after it, rounded, and the
    points of `run` beyond. The handle is None if the cut falls on a
    straight segment. Next to the new handle, a point that TrueType left
    implied is implied no longer, so it is rounded.
    """
    frame = [_upright(point, style) for point in run]
    flags = implied(run)
    vertical = Line((u, 0), (u, 1))
    for start in range(len(run) - 1):
        if not run[start].on_curve:
            continue
        end = start + 1 if run[start + 1].on_curve else start + 2
        p0, p2 = frame[start][:2], frame[end][:2]
        if not p0[0] < u < p2[0]:
            continue
        rest = list(run[end:])
        if flags[end]:
            rest[0] = fontforge.point(round(rest[0].x), round(rest[0].y), True)
        if end == start + 1:
            point = lerp(p0, p2, (u - p0[0]) / (p2[0] - p0[0]))
            return rounded(style.slanted(*point)), None, rest
        p1 = frame[start + 1][:2]
        t = vertical.crossing(p0, p1, p2)
        point, control = quadratic(p0, p1, p2, t), lerp(p1, p2, t)
        return (
            rounded(style.slanted(*point)),
            rounded(style.slanted(*control)),
            rest,
        )
    raise ValueError("Expected the ogonek to join the bowl's curve")
