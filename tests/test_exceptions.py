import requests

from friendrequest import UnexpectedRequest


def test_unexpected_request_is_connection_error() -> None:
    """Test that `UnexpectedRequest` is handled like a real network failure."""

    assert issubclass(UnexpectedRequest, requests.ConnectionError)
