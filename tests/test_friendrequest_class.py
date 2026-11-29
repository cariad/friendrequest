from contextlib import suppress
from io import BytesIO
from typing import Any
from unittest.mock import Mock, patch

import requests
from pytest import mark, raises
from requests.auth import HTTPBasicAuth, HTTPProxyAuth

from friendrequest import FriendRequest, UnexpectedRequest

UNPREPARABLE = mark.parametrize(
    ("url", "kwargs", "error_type", "error"),
    [
        (
            "example.com",
            {},
            requests.exceptions.MissingSchema,
            (
                "Invalid URL 'example.com': No scheme supplied. "
                "Perhaps you meant https://example.com?"
            ),
        ),
        (
            "https://",
            {},
            requests.exceptions.InvalidURL,
            "Invalid URL 'https://': No host supplied",
        ),
        (
            "https://example.com",
            {"json": object()},
            TypeError,
            "Object of type object is not JSON serializable",
        ),
        (
            "https://example.com",
            {
                "hooks": {
                    "invalid": lambda r: r,
                },
            },
            ValueError,
            'Unsupported event specified, with event name "invalid"',
        ),
    ],
)
"""Requests that `requests` can't build or prepare, and the errors that it raises."""


def test_expect_met_is_still_unexpected() -> None:
    """Test that meeting the global expectations doesn't make a request expected."""

    friend_request = FriendRequest()
    friend_request.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as raised:
        friend_request.get(
            "https://example.com",
            headers={"authorization": "my-api-key"},
        )

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


@mark.parametrize(
    ("auth", "name"),
    [
        (("u", "p"), "Authorization"),
        (HTTPBasicAuth("u", "p"), "Authorization"),
        (HTTPProxyAuth("u", "p"), "Proxy-Authorization"),
    ],
)
def test_expect_sees_basic_auth_header(auth: Any, name: str) -> None:
    """Test that the global expectations see the HTTP Basic authentication header."""

    friend_request = FriendRequest()
    friend_request.expect.header(name, "Basic dTpw")

    with raises(UnexpectedRequest) as raised:
        friend_request.get("https://example.com", auth=auth)

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


def test_expect_unmet_by_unpreparable_request_is_not_checked() -> None:
    """Test that an unpreparable request isn't checked against the expectations."""

    friend_request = FriendRequest()
    friend_request.expect.header("X", "1")

    with raises(requests.exceptions.InvalidHeader) as raised:
        friend_request.get("https://example.com", headers={"X": 1})

    expect = (
        "Header part (1) from ('X', 1) must be of type str or bytes, not <class 'int'>"
    )

    assert str(raised.value) == expect


def test_expect_unmet_is_unexpected() -> None:
    """Test that a request that doesn't meet a global expectation is unexpected."""

    friend_request = FriendRequest()
    friend_request.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as raised:
        friend_request.get("https://example.com")

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(raised.value) == expect


@mark.parametrize(
    "name",
    [
        "codes",
        "exceptions",
        "HTTPError",
        "RequestException",
        "Response",
    ],
)
def test_forwards_attribute(name: str) -> None:
    """Test that attributes `FriendRequest` doesn't define forward to `requests`."""

    assert getattr(FriendRequest(), name) is getattr(requests, name)


@mark.parametrize(
    ("function", "args", "expect"),
    [
        ("delete", (), {}),
        ("get", (), {"params": None}),
        ("get", ({"a": 1},), {"params": {"a": 1}}),
        ("head", (), {}),
        ("options", (), {}),
        ("patch", (), {"data": None}),
        ("patch", ("body",), {"data": "body"}),
        ("post", (), {"data": None, "json": None}),
        ("post", ("body", {"a": 1}), {"data": "body", "json": {"a": 1}}),
        ("put", (), {"data": None}),
        ("put", ("body",), {"data": "body"}),
    ],
)
def test_function_calls_request(
    function: str,
    args: tuple[Any, ...],
    expect: dict[str, Any],
) -> None:
    """Test that each HTTP method function passes its arguments on to `request`."""

    friend_request = FriendRequest()

    with patch.object(friend_request, "request") as request:
        getattr(friend_request, function)(
            "https://example.com",
            *args,
            foo="bar",
        )

    request.assert_called_once_with(
        function.upper(),
        "https://example.com",
        **expect,
        foo="bar",
    )


def test_missing_attribute_raises() -> None:
    """Test that attributes that `requests` doesn't have raise an attribute error."""

    with raises(AttributeError):
        _ = FriendRequest().not_a_requests_attribute


def test_request_does_not_call_authentication_handler() -> None:
    """Test that an unexpected request doesn't call the authentication handler."""

    auth = Mock()

    with raises(UnexpectedRequest):
        FriendRequest().request(
            "GET",
            "https://example.com",
            auth=auth,
        )

    auth.assert_not_called()


def test_request_does_not_read_files() -> None:
    """Test that an unexpected upload leaves the code under test's files unread."""

    file = BytesIO(b"example")

    with raises(UnexpectedRequest):
        FriendRequest().request(
            "POST",
            "https://example.com",
            files={"file": file},
        )

    assert file.tell() == 0


@mark.parametrize(
    ("method", "url"),
    [
        ("GET", "https://example.com"),
        ("get", "https://example.com"),
        (b"GET", "https://example.com"),
        (b"get", "https://example.com"),
        ("GET", b"https://example.com"),
    ],
)
def test_request_normalises_method_and_url(
    method: str | bytes,
    url: str | bytes,
) -> None:
    """Test that `request` reports the method and URL like `requests` normalises it."""

    with raises(UnexpectedRequest) as raised:
        FriendRequest().request(method, url)

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


def test_request_prepares_request() -> None:
    """Test that `UnexpectedRequest` describes the request's parameters and headers."""

    with raises(UnexpectedRequest) as raised:
        FriendRequest().request(
            "GET",
            "https://example.com",
            headers={"X-Example": "1"},
            params={"a": "1"},
            timeout=5,
        )

    expect = "Unexpected GET https://example.com/?a=1: no matching expectation"

    assert str(raised.value) == expect
    assert isinstance(raised.value.request, requests.PreparedRequest)
    assert raised.value.request.headers["X-Example"] == "1"


@UNPREPARABLE
def test_request_reraises_unpreparable_request(
    url: str,
    kwargs: dict[str, Any],
    error_type: type[Exception],
    error: str,
) -> None:
    """Test that a request `requests` can't prepare raises the error `requests` does."""

    with raises(error_type) as raised:
        FriendRequest().request("get", url, **kwargs)

    assert not isinstance(raised.value, UnexpectedRequest)
    assert str(raised.value) == error


def test_unexpected_request_survives_exception_handling() -> None:
    """Test that code under test can't swallow an unexpected request by accident."""

    with (
        raises(UnexpectedRequest),
        suppress(Exception),
    ):
        FriendRequest().get("https://example.com")


@mark.parametrize(
    "name",
    [
        "adapters",
        "api",
        "packages",
        "Session",
        "session",
        "sessions",
        "urllib3",
    ],
)
def test_unsupported_attribute_raises(name: str) -> None:
    """Test that attributes that could send real requests aren't forwarded."""

    with raises(AttributeError) as raised:
        getattr(FriendRequest(), name)

    expect = f"friendrequest doesn't support requests.{name} yet"

    assert str(raised.value) == expect
