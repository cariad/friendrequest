from pytest import raises

from friendrequest.call import Call
from friendrequest.expected_response import ExpectedResponse


def test_response_defaults() -> None:
    """Test that a call gets the default response unless it's given one."""

    assert Call("GET", "https://example.com/").response == ExpectedResponse()


def test_response_is_compared() -> None:
    """Test that calls with different responses aren't equal."""

    a = Call("GET", "https://example.com/")
    b = Call("GET", "https://example.com/", response=ExpectedResponse(status=404))

    assert a != b


def test_response_is_keyword_only() -> None:
    """Test that a call's response can't be passed by position."""

    with raises(TypeError):
        Call("GET", "https://example.com/", ExpectedResponse())  # type: ignore[call-arg]
