import copy
import pickle
from collections.abc import Callable

from pytest import mark, raises

from friendrequest import MissedCalls
from friendrequest.call import Call


@mark.parametrize(
    "duplicate",
    [
        copy.copy,
        copy.deepcopy,
        lambda e: pickle.loads(pickle.dumps(e)),
    ],
)
def test_duplicate_keeps_state(
    duplicate: Callable[[MissedCalls], MissedCalls],
) -> None:
    """Test that duplicating `MissedCalls` keeps state set after init."""

    exception = MissedCalls([Call("GET", "https://example.com/")])
    exception.add_note("extra diagnostics")

    duplicated = duplicate(exception)

    assert isinstance(duplicated, MissedCalls)
    assert duplicated.__notes__ == ["extra diagnostics"]
    assert duplicated.calls == (Call("GET", "https://example.com/"),)
    assert str(duplicated) == str(exception)


def test_calls() -> None:
    """Test that `MissedCalls` exposes the missed calls in order."""

    first = Call("GET", "https://example.com/first")
    second = Call("POST", "https://example.com/second")

    assert MissedCalls([first, second]).calls == (first, second)


def test_calls_are_read_only() -> None:
    """Test that `MissedCalls` doesn't allow its missed calls to be replaced."""

    exception = MissedCalls([Call("GET", "https://example.com/")])

    with raises(AttributeError):
        exception.calls = ()  # type: ignore[misc]


def test_calls_do_not_follow_source() -> None:
    """Test that `MissedCalls` keeps its calls even if the source list changes."""

    calls = [Call("GET", "https://example.com/")]
    exception = MissedCalls(calls)

    calls.clear()

    assert exception.calls == (Call("GET", "https://example.com/"),)


def test_is_an_assertion_error() -> None:
    """Test that `MissedCalls` is an `AssertionError`."""

    assert MissedCalls.__bases__ == (AssertionError,)


def test_repr() -> None:
    """Test that `MissedCalls`'s repr describes the missed calls."""

    exception = MissedCalls([Call("GET", "https://example.com/")])

    expect = (
        "MissedCalls('1 expected call was never made:\\n  GET https://example.com/')"
    )

    assert repr(exception) == expect


def test_str_one() -> None:
    """Test that `MissedCalls` describes one missed call."""

    exception = MissedCalls([Call("GET", "https://example.com/?page=2")])

    expect = "1 expected call was never made:\n  GET https://example.com/?page=2"

    assert str(exception) == expect


def test_str_several() -> None:
    """Test that `MissedCalls` describes several missed calls in order."""

    exception = MissedCalls(
        [
            Call("GET", "https://example.com/first"),
            Call("POST", "https://example.com/second"),
        ]
    )

    expect = (
        "2 expected calls were never made:\n"
        "  GET https://example.com/first\n"
        "  POST https://example.com/second"
    )

    assert str(exception) == expect
