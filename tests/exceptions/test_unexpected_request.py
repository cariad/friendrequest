import pickle

import requests

from friendrequest import UnexpectedRequest


def test_is_connection_error() -> None:
    """Test that `UnexpectedRequest` is handled like a real network failure."""

    assert issubclass(UnexpectedRequest, requests.ConnectionError)


def test_pickles() -> None:
    """Test that `UnexpectedRequest` survives a pickle round trip."""

    request = requests.Request(
        method="GET",
        url="https://example.com",
    )

    exception = UnexpectedRequest(request, "not implemented")

    unpickled = pickle.loads(pickle.dumps(exception))

    expect = "Unexpected GET https://example.com: not implemented"

    assert isinstance(unpickled, UnexpectedRequest)
    assert unpickled.request
    assert unpickled.request.method == "GET"
    assert unpickled.request.url == "https://example.com"
    assert str(unpickled) == expect


def test_repr() -> None:
    """Test that `UnexpectedRequest`'s repr describes the unexpected request."""

    request = requests.Request(
        method="GET",
        url="https://example.com",
    )

    exception = UnexpectedRequest(request, "not implemented")

    expect = "UnexpectedRequest('Unexpected GET https://example.com: not implemented')"

    assert repr(exception) == expect
