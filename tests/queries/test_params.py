from pytest import mark

from friendrequest.queries import get_param_problems


@mark.parametrize(
    ("actual", "expect"),
    [
        ({}, {}),
        ({"a": ["1"]}, {"a": ["1"]}),
        ({"a": ["1", "2"]}, {"a": ["1", "2"]}),
        ({"a": [""]}, {"a": [""]}),
        # Query parameters are expected in any order.
        ({"a": ["1"], "b": ["2"]}, {"b": ["2"], "a": ["1"]}),
    ],
)
def test_expected_params(
    actual: dict[str, list[str]],
    expect: dict[str, list[str]],
) -> None:
    """Test that exactly the expected query parameters have no problems."""

    assert get_param_problems(actual, expect) == []


@mark.parametrize(
    ("actual", "expect", "problems"),
    [
        (
            {},
            {"a": ["1"]},
            ["expected query parameter 'a' but saw none"],
        ),
        (
            {"b": ["1"], "c": ["2"]},
            {"a": ["1"], "b": ["1"], "c": ["2"]},
            ["expected query parameter 'a' but saw 'b', 'c'"],
        ),
        (
            {"a": ["2"]},
            {"a": ["1"]},
            ["expected query parameter 'a' value '1' but saw '2'"],
        ),
        # Query parameter names and values are compared case-sensitively.
        (
            {"a": ["B"]},
            {"a": ["b"]},
            ["expected query parameter 'a' value 'b' but saw 'B'"],
        ),
        (
            {"A": ["1"]},
            {"a": ["1"]},
            [
                "expected query parameter 'a' but saw 'A'",
                "unexpected query parameter 'A'",
            ],
        ),
        (
            {"a": ["1", "2"]},
            {"a": ["1"]},
            ["expected query parameter 'a' value '1' but saw ['1', '2']"],
        ),
        (
            {"a": ["1"]},
            {"a": ["1", "2"]},
            ["expected query parameter 'a' values ['1', '2'] but saw '1'"],
        ),
        # A repeated query parameter's values are expected in order.
        (
            {"a": ["2", "1"]},
            {"a": ["1", "2"]},
            ["expected query parameter 'a' values ['1', '2'] but saw ['2', '1']"],
        ),
        (
            {"a": ["1"]},
            {},
            ["unexpected query parameter 'a'"],
        ),
        # Every problem is reported, in expectation order then the unexpected.
        (
            {"d": ["4"], "b": ["0"], "e": ["5"]},
            {"a": ["1"], "b": ["2"]},
            [
                "expected query parameter 'a' but saw 'd', 'b', 'e'",
                "expected query parameter 'b' value '2' but saw '0'",
                "unexpected query parameter 'd'",
                "unexpected query parameter 'e'",
            ],
        ),
    ],
)
def test_unexpected_params(
    actual: dict[str, list[str]],
    expect: dict[str, list[str]],
    problems: list[str],
) -> None:
    """Test that anything but exactly the expected query parameters is a problem."""

    assert get_param_problems(actual, expect) == problems
