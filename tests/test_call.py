from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expected_response import ExpectedResponse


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
        Call(
            "GET",
            "https://example.com/",
            ExpectedResponse(),  # type: ignore[call-arg]
        )
