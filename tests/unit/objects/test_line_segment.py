import pytest
from skspatial.objects import LineSegment, Point

from tests.unit.objects.test_line import (
    LINES_MUST_BE_COPLANAR,
    LINES_MUST_HAVE_SAME_DIMENSION,
    LINES_MUST_NOT_BE_PARALLEL,
)

LINE_SEGMENTS_MUST_INTERSECT = "The line segments must intersect."


@pytest.mark.parametrize(("point_a", "point_b"), [([0, 0], [1, 0]), ([-1, -1], [2, -1]), ([1, 2, 3], [4, 5, 6])])
def test_initialize(point_a, point_b):
    segment = LineSegment(point_a, point_b)

    assert isinstance(segment.point_a, Point)
    assert isinstance(segment.point_b, Point)

    assert segment.point_a.is_close(point_a)
    assert segment.point_b.is_close(point_b)


@pytest.mark.parametrize(
    ("point_a", "point_b"),
    [([0, 0], [1]), ([-1, -1], [-1, -1, -1])],
)
def test_points_must_have_same_dimension(point_a, point_b):
    with pytest.raises(ValueError, match="The endpoints must have the same dimension."):
        LineSegment(point_a, point_b)


@pytest.mark.parametrize(
    ("point_a", "point_b"),
    [([0, 0], [0, 0]), ([-1, -1], [-1, -1]), ([2, 2, 2], [2, 2, 2])],
)
def test_points_must_not_be_equal(point_a, point_b):
    with pytest.raises(ValueError, match="The endpoints must not be equal."):
        LineSegment(point_a, point_b)


@pytest.mark.parametrize(
    ("point_a", "point_b", "dimension_expected"),
    [([0, 0], [1, 0], 2), ([0, 0, 0], [1, 1, 1], 3), ([0], [1], 1)],
)
def test_dimension(point_a, point_b, dimension_expected):
    segment = LineSegment(point_a, point_b)

    assert segment.dimension == dimension_expected


@pytest.mark.parametrize(
    ("segment", "point", "bool_expected"),
    [
        (LineSegment([0, 0], [1, 0]), [0, 0], True),
        (LineSegment([0, 0], [1, 0]), [1, 0], True),
        (LineSegment([0, 0], [1, 0]), [0.5, 0], True),
        (LineSegment([0, 0], [1, 0]), [2, 0], False),
        (LineSegment([0, 0], [1, 0]), [-2, 0], False),
        (LineSegment([0, 0], [1, 0]), [0, 1], False),
        (LineSegment([0, 0], [1, 0]), [1, 1], False),
        (LineSegment([0, 0], [1, 0]), [0.5, 1], False),
        (LineSegment([2, 4], [3, 3]), [2, 4], True),
        (LineSegment([2, 4], [3, 3]), [3, 3], True),
        (LineSegment([2, 4], [3, 3]), [2.5, 3.5], True),
        (LineSegment([2, 4], [3, 3]), [3, 4], False),
        (LineSegment([0, 0], [1, 0]), [1e-15, 1e-15], True),
        (LineSegment([0, 0], [1, 0]), [-1e-3, 0], False),
    ],
)
def test_contains_point(segment, point, bool_expected):
    assert segment.contains_point(point) is bool_expected


@pytest.mark.parametrize(
    ("segment", "point", "bool_expected"),
    [
        (LineSegment([0, 0], [1, 0]), [1e-3, 0], True),
        (LineSegment([0, 0], [1, 0]), [-1e-3, 0], True),
        (LineSegment([0, 0], [1, 0]), [1, 1e-3], True),
        (LineSegment([0, 0], [1, 0]), [1, -1e-3], True),
        (LineSegment([0, 0], [2, 0]), [1, 1e-3], True),
        (LineSegment([0, 0], [2, 0]), [1, -1e-3], True),
    ],
)
def test_contains_point_with_tolerance(segment, point, bool_expected):
    assert segment.contains_point(point, abs_tol=1e-1) is bool_expected


@pytest.mark.parametrize(
    ("segment_a", "segment_b", "array_expected"),
    [
        (LineSegment([0, 0], [1, 0]), LineSegment([0, 0], [0, 1]), [0, 0]),
        (LineSegment([-1, 0], [1, 0]), LineSegment([0, -1], [0, 1]), [0, 0]),
        (LineSegment([0, 0], [2, 0]), LineSegment([1, 0], [1, 1]), [1, 0]),
        (LineSegment([3.4, -1.5], [-7.0, -1.3]), LineSegment([2.7, 9.3], [-7.0, -1.3]), [-7.0, -1.3]),
        (LineSegment([0, 0], [1, 1]), LineSegment([0.1, 0.2], [0.7, 0.7]), [0.7, 0.7]),
        (
            LineSegment([-4.0, 6.3, -8.2], [2.0, 4.6, -6.2]),
            LineSegment([-8.9, -4.5, 3.1], [-2.2, 5.79, -7.6]),
            [-2.2, 5.79, -7.6],
        ),
    ],
)
def test_intersect_line_segment(segment_a, segment_b, array_expected):
    point_intersection = segment_a.intersect_line_segment(segment_b)
    assert point_intersection.is_close(array_expected)


def test_tol_endpoint():
    segment_a = LineSegment([0, 0], [1, 0])
    segment_b = LineSegment([1.01, 0], [1.01, 1])

    assert not segment_a.contains_point([1.01, 0])
    assert segment_a.contains_point([1.01, 0], tol_endpoint=0.1)

    with pytest.raises(ValueError, match=LINE_SEGMENTS_MUST_INTERSECT):
        segment_a.intersect_line_segment(segment_b)

    assert segment_a.intersect_line_segment(segment_b, tol_endpoint=0.1).is_close([1.01, 0])


@pytest.mark.parametrize(
    ("segment_a", "segment_b", "message_expected"),
    [
        (LineSegment([0, 0], [2, 0]), LineSegment([1, 1], [1, 2]), LINE_SEGMENTS_MUST_INTERSECT),
        (LineSegment([1, 1], [1, 2]), LineSegment([0, 0], [2, 0]), LINE_SEGMENTS_MUST_INTERSECT),
        (LineSegment([0, 0], [2, 0]), LineSegment([1, -1], [1, -2]), LINE_SEGMENTS_MUST_INTERSECT),
        (LineSegment([0, 0], [1, 0]), LineSegment([0, 1], [1, 1]), LINES_MUST_NOT_BE_PARALLEL),
        (LineSegment([0, 0, 0], [1, 0, 0]), LineSegment([0, 0], [1, 0]), LINES_MUST_HAVE_SAME_DIMENSION),
        (LineSegment([0, 0, 0], [1, 1, 1]), LineSegment([0, 1, 0], [-1, 1, 0]), LINES_MUST_BE_COPLANAR),
    ],
)
def test_intersect_line_segment_failure(segment_a, segment_b, message_expected):
    with pytest.raises(ValueError, match=message_expected):
        segment_a.intersect_line_segment(segment_b)
