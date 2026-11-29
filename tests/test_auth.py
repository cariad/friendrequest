from typing import Any, NamedTuple
from unittest.mock import Mock

from pytest import mark
from requests.auth import HTTPBasicAuth, HTTPDigestAuth, HTTPProxyAuth

from friendrequest.auth import get_basic_auth


class _Credentials(NamedTuple):
    """A tuple subclass of a username and password."""

    username: str
    password: str


class _SubclassedBasicAuth(HTTPBasicAuth):
    """An `HTTPBasicAuth` subclass, which could override `__call__`."""


@mark.parametrize(
    "auth",
    [
        ("u", "p"),
        (b"u", b"p"),
        ("", ""),
        _Credentials("u", "p"),
        HTTPBasicAuth("u", "p"),
        HTTPProxyAuth("u", "p"),
    ],
)
def test_get_basic_auth_returns_basic_auth(auth: Any) -> None:
    """Test that `get_basic_auth` returns an HTTP Basic `auth` argument unchanged."""

    assert get_basic_auth(auth) is auth


@mark.parametrize(
    "auth",
    [
        None,
        (),
        ("u",),
        ("u", "p", "x"),
        ["u", "p"],
        "u:p",
        HTTPDigestAuth("u", "p"),
        _SubclassedBasicAuth("u", "p"),
    ],
)
def test_get_basic_auth_returns_none(auth: Any) -> None:
    """Test that `get_basic_auth` returns `None` for any other `auth` argument."""

    assert get_basic_auth(auth) is None


def test_get_basic_auth_does_not_call_handler() -> None:
    """Test that `get_basic_auth` doesn't call the authentication handler it rejects."""

    auth = Mock()

    assert get_basic_auth(auth) is None

    auth.assert_not_called()
