"""y: a straight descender instead of Roboto's hooked tail."""

from .base import Customization
from .geometry import Line, rounded
from .outline import contour, replace_contours, single_contour


class StraightTailY(Customization):
    name = "straight-y"
    summary = (
        "y: straight tail cut flat at the descender, as in JetBrains Mono and DM Mono"
    )
    redraws = ("y",)
    inherits = (
        "yacute",  # ý
        "ycircumflex",  # ŷ
        "ydieresis",  # ÿ
        "ygrave",  # ỳ
        "uni1EF5",  # ỵ
        "uni1EF7",  # ỷ
        "uni1EF9",  # ỹ
        "uni0443",  # Cyrillic у
        "uni045E",  # Cyrillic ў
        "uni04EF",  # Cyrillic ӯ
        "uni04F1",  # Cyrillic ӱ
        "uni04F3",  # Cyrillic ӳ
    )

    TOLERANCE = 4
    # Upstream tapers the right stroke from the x-height into the junction so
    # the join stays optically balanced: the horizontal width at the junction
    # is 82% to 88% of the top width in Light through Bold (96% to 100% in
    # Thin). Much narrower would no longer read as the same stroke.
    MIN_TAIL = 0.75

    def redraw(self, font, style):
        """Extend the right stroke straight down from upstream's junction.

        The outline is a v whose right stroke runs from the top-right corner
        down to where the hook starts, tapering slightly as it descends, and
        whose left arm's outer edge meets that stroke at a junction just above
        the baseline. Everything between the junction and the hook start is
        the tail. It is replaced by a straight stroke cut flat at the
        descender, with its left edge parallel to the right edge through the
        junction—preserving Roboto's taper at the join instead of widening the
        tail back to the arm's top width.
        """
        glyph = font["y"]
        original = single_contour(glyph)
        points = list(original)
        count = len(points)
        top = max(point.y for point in points)

        def at_top(index):
            # Some italics place the right arm's corners a unit or two lower.
            return points[index].y >= top - self.TOLERANCE

        corners = sorted(
            (i for i, point in enumerate(points) if point.on_curve and at_top(i)),
            key=lambda i: points[i].x,
        )
        if len(corners) != 4:
            raise ValueError("Expected y to have four corners at the x-height")
        top_left, top_right = corners[0], corners[-1]

        def neighbour(index, step):
            index = (index + step) % count
            if not points[index].on_curve:
                raise ValueError("Expected straight edges next to the top corners of y")
            return index

        # Walk from the left arm's outer corner toward its junction with the tail.
        step = 1 if not at_top(neighbour(top_left, 1)) else -1
        junction = neighbour(top_left, step)
        hook_start = neighbour(top_right, -step)
        top_inner = neighbour(top_right, step)
        if not at_top(top_inner) or points[hook_start].y >= points[junction].y:
            raise ValueError("Unexpected y structure")

        def xy(index):
            return points[index].x, points[index].y

        right_edge = Line(xy(top_right), xy(hook_start))
        top_width = abs(points[top_right].x - points[top_inner].x)
        width = -right_edge.offset(xy(junction))
        if not self.MIN_TAIL * top_width <= width <= top_width + 1:
            raise ValueError("Tail width at the junction is out of range")
        if not 0 <= points[junction].y < top / 2:
            raise ValueError("Tail joins the left arm at an unexpected height")
        tail_edge = right_edge.shifted(-width)
        foot = style.descender
        foot_points = [
            rounded((tail_edge.x_at(foot), foot)),
            rounded((right_edge.x_at(foot), foot)),
        ]

        # Keep the run from the top-right corner around to the junction.
        kept = []
        index = top_right
        while index != junction:
            kept.append(points[index])
            index = (index + step) % count
        outline = kept + [points[junction]] + foot_points
        if step < 0:
            outline.reverse()
        replace_contours(glyph, [contour(outline, like=original)])
