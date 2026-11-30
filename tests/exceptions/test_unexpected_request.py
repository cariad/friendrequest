import copy
import pickle
from collections.abc import Callable

from pytest import mark

from friendrequest import UnexpectedRequest
from tests.request_helpers import make_request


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

    assert isinstance(duplicated, UnexpectedRequest)
    assert duplicated.__notes__ == ["extra diagnostics"]
    assert duplicated.problem == "not implemented"
    assert duplicated.request.method == "GET"
    assert duplicated.request.url == "https://example.com/"
    assert str(duplicated) == str(exception)


def test_problem() -> None:
    """Test that `UnexpectedRequest` exposes the problem with the request."""

    exception = UnexpectedRequest(make_request(), "not implemented")

    assert exception.problem == "not implemented"


def test_repr() -> None:
    """Test that `UnexpectedRequest`'s repr describes the unexpected request."""

    exception = UnexpectedRequest(make_request(), "not implemented")

    expect = "UnexpectedRequest('Unexpected GET https://example.com/: not implemented')"

    assert repr(exception) == expect


def test_request() -> None:
    """Test that `UnexpectedRequest` exposes the unexpected request."""

    request = make_request()

    assert UnexpectedRequest(request, "not implemented").request is request


def test_str() -> None:
    """Test that `UnexpectedRequest` describes the request's call and its problem."""

    exception = UnexpectedRequest(
        make_request(url="https://example.com/profile", method="POST"),
        "not implemented",
    )

    assert (
        str(exception) == "Unexpected POST https://example.com/profile: not implemented"
    )
