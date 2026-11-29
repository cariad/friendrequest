import copy
import pickle
from collections.abc import Callable

from pytest import mark

from friendrequest import UnexpectedRequest
from tests.request_helpers import make_request


def test_is_not_exception() -> None:
    """Test that handling `Exception` can't swallow `UnexpectedRequest`."""

    assert not issubclass(UnexpectedRequest, Exception)


def test_pickles() -> None:
    """Test that `UnexpectedRequest` survives a pickle round trip."""

    exception = UnexpectedRequest(make_request(), "not implemented")

    unpickled = pickle.loads(pickle.dumps(exception))

    expect = "Unexpected GET https://example.com/: not implemented"

    assert isinstance(unpickled, UnexpectedRequest)
    assert unpickled.request.method == "GET"
    assert unpickled.request.url == "https://example.com/"
    assert str(unpickled) == expect


@mark.parametrize(
    "duplicate",
    [
        copy.copy,
        copy.deepcopy,
        lambda e: pickle.loads(pickle.dumps(e)),
    ],
)
def test_duplicate_keeps_state(
    duplicate: Callable[[UnexpectedRequest], UnexpectedRequest],
) -> None:
    """Test that duplicating `UnexpectedRequest` keeps state set after init."""

    exception = UnexpectedRequest(make_request(), "not implemented")
    exception.add_note("extra diagnostics")

    duplicated = duplicate(exception)

    assert duplicated.__notes__ == ["extra diagnostics"]
    assert duplicated.request.url == "https://example.com/"
    assert str(duplicated) == str(exception)


def test_repr() -> None:
    """Test that `UnexpectedRequest`'s repr describes the unexpected request."""

    exception = UnexpectedRequest(make_request(), "not implemented")

    expect = "UnexpectedRequest('Unexpected GET https://example.com/: not implemented')"

    assert repr(exception) == expect
