from pytest import mark

from friendrequest.call import Call
from friendrequest.expected_response import ExpectedResponse
from friendrequest.queries import get_call_problems
from tests.request_helpers import make_request


@mark.parametrize(
    ("expect_url", "url"),
    [
        ("https://example.com/a", "https://example.com/a"),
        ("https://example.com/a?b=1&c=2", "https://example.com/a?b=1&c=2"),
        # Query parameters are expected in any order.
        ("https://example.com/a?b=1&c=2", "https://example.com/a?c=2&b=1"),
        # Query parameters are compared decoded.
        ("https://example.com/a?b=c+d", "https://example.com/a?b=c%20d"),
    ],
)
def test_next_call(expect_url: str, url: str) -> None:
    """Test that a request that's the next expected call has no problems."""

    calls = [
        Call("GET", expect_url),
        Call("GET", "https://example.com/b"),
    ]

    assert get_call_problems(make_request(url=url), calls) == []


def test_no_more_calls() -> None:
    """Test that a request is a problem when no more calls are expected."""

    assert get_call_problems(make_request(), []) == ["no more calls expected"]


@mark.parametrize(
    ("method", "url"),
    [
        # Expected later, not next.
        ("GET", "https://example.com/b"),
        ("POST", "https://example.com/a?c=d"),
        ("GET", "https://example.org/a?c=d"),
        # The right query parameters don't make another path the expected call.
        ("GET", "https://example.com/b?c=d"),
    ],
)
def test_not_next_call(method: str, url: str) -> None:
    """Test that a request with another method or URL isn't the next expected call."""

    calls = [
        Call("GET", "https://example.com/a?c=d"),
        Call("GET", "https://example.com/b"),
    ]

    request = make_request(method=method, url=url)

    expect = ["expected GET https://example.com/a?c=d next"]

    assert get_call_problems(request, calls) == expect


def test_param_problems() -> None:
    """Test that the next expected call's query parameter problems are reported."""

    calls = [Call("GET", "https://example.com/a?b=1")]

    request = make_request(url="https://example.com/a?b=2&c=3")

    expect = [
        "expected query parameter 'b' value '1' but saw '2'",
        "unexpected query parameter 'c'",
    ]

    assert get_call_problems(request, calls) == expect


def test_response_is_not_compared() -> None:
    """Test that a call's response doesn't affect whether a request is expected."""

    calls = [
        Call(
            "GET",
            "https://example.com/",
            response=ExpectedResponse(status=404),
        ),
    ]

    assert get_call_problems(make_request(), calls) == []
