from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expected_body import ExpectedBody
from friendrequest.expected_response import ExpectedResponse


def test_body_defaults() -> None:
    """Test that a call expects any body unless it's given one."""

    assert Call("GET", "https://example.com/").body is None


@mark.parametrize(
    "body",
    [
        ExpectedBody(b""),
        ExpectedBody(b"{}", json=True),
    ],
)
def test_body_is_compared(body: ExpectedBody) -> None:
    """Test that calls with different expected bodies aren't equal."""

    a = Call("GET", "https://example.com/")
    b = Call("GET", "https://example.com/", body=body)

    assert a != b


def test_body_is_keyword_only() -> None:
    """Test that a call's body can't be passed by position."""

    with raises(TypeError):
        Call(
            "GET",
            "https://example.com/",
            ExpectedBody(b""),  # type: ignore[call-arg]
        )


def test_effect_defaults() -> None:
    """Test that a call describes no effect unless it's given one."""

    assert Call("GET", "https://example.com/").effect is None


@mark.parametrize(
    "effect",
    [
        ExpectedResponse(status=404),
        ValueError("foo"),
    ],
)
def test_effect_is_compared(effect: Exception | ExpectedResponse) -> None:
    """Test that calls with different effects aren't equal."""

    a = Call("GET", "https://example.com/")
    b = Call("GET", "https://example.com/", effect=effect)

    assert a != b


def test_effect_is_keyword_only() -> None:
    """Test that a call's effect can't be passed by position."""

    with raises(TypeError):
        Call(  # type: ignore[call-arg]
            "GET",
            "https://example.com/",
            ExpectedResponse(),  # type: ignore[arg-type]
        )
