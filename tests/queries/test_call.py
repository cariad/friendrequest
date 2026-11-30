from friendrequest.call import Call
from friendrequest.expected_response import ExpectedResponse
from friendrequest.queries import get_call_problems
from tests.request_helpers import make_request


def test_next_call() -> None:
    """Test that a request that's the next expected call has no problems."""

    calls = [
        Call("GET", "https://example.com/a"),
        Call("GET", "https://example.com/b"),
    ]

    request = make_request(url="https://example.com/a")

    assert get_call_problems(request, calls) == []


def test_no_more_calls() -> None:
    """Test that a request is a problem when no more calls are expected."""

    assert get_call_problems(make_request(), []) == ["no more calls expected"]


def test_out_of_order() -> None:
    """Test that a request that's expected later isn't expected next."""

    calls = [
        Call("GET", "https://example.com/a"),
        Call("GET", "https://example.com/b"),
    ]

    request = make_request(url="https://example.com/b")

    expect = ["expected GET https://example.com/a next"]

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


def test_wrong_method() -> None:
    """Test that a request with another method isn't the next expected call."""

    calls = [Call("GET", "https://example.com/")]

    request = make_request(method="POST")

    expect = ["expected GET https://example.com/ next"]

    assert get_call_problems(request, calls) == expect


def test_wrong_url() -> None:
    """Test that a request to another URL isn't the next expected call."""

    calls = [Call("GET", "https://example.com/")]

    request = make_request(url="https://example.org")

    expect = ["expected GET https://example.com/ next"]

    assert get_call_problems(request, calls) == expect
