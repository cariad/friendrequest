from io import BytesIO
from typing import Any
from unittest.mock import Mock

import requests
from pytest import mark, raises
from requests.auth import HTTPBasicAuth, HTTPProxyAuth

from friendrequest.request import prepare_request


@mark.parametrize(
    ("auth", "name"),
    [
        (("u", "p"), "Authorization"),
        (HTTPBasicAuth("u", "p"), "Authorization"),
        (HTTPProxyAuth("u", "p"), "Proxy-Authorization"),
    ],
)
def test_prepare_request_applies_basic_auth(auth: Any, name: str) -> None:
    """Test that `prepare_request` sets the HTTP Basic authentication header."""

    request = prepare_request("GET", "https://example.com", auth=auth)

    assert request.headers[name] == "Basic dTpw"


def test_prepare_request_does_not_call_authentication_handler() -> None:
    """Test that `prepare_request` doesn't call any other authentication handler."""

    auth = Mock()

    prepare_request("GET", "https://example.com", auth=auth)

    auth.assert_not_called()


def test_prepare_request_does_not_read_files() -> None:
    """Test that `prepare_request` leaves the code under test's files unread."""

    file = BytesIO(b"example")

    prepare_request("POST", "https://example.com", files={"file": file})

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
def test_prepare_request_normalises_method_and_url(
    method: str | bytes,
    url: str | bytes,
) -> None:
    """Test that `prepare_request` normalises the method and URL like `requests`."""

    request = prepare_request(method, url)

    assert request.method == "GET"
    assert request.url == "https://example.com/"


def test_prepare_request_passes_request_arguments() -> None:
    """Test that `prepare_request` passes on the arguments that describe the request."""

    hook = Mock()

    request = prepare_request(
        "POST",
        "https://example.com",
        cookies={"c": "1"},
        headers={"X-Example": "1"},
        hooks={"response": hook},
        json={"j": 1},
        params={"p": "1"},
        timeout=5,
    )

    assert request.url == "https://example.com/?p=1"
    assert request.headers["X-Example"] == "1"
    assert request.headers["Cookie"] == "c=1"
    assert request.headers["Content-Type"] == "application/json"
    assert request.body in ('{"j": 1}', b'{"j": 1}', b'{"j":1}')
    assert request.hooks["response"] == [hook]


def test_prepare_request_passes_data() -> None:
    """Test that `prepare_request` passes on a form-encoded body."""

    request = prepare_request("POST", "https://example.com", data={"d": "1"})

    assert request.body == "d=1"


@mark.parametrize(
    ("url", "kwargs", "error_type"),
    [
        ("example.com", {}, requests.exceptions.MissingSchema),
        ("https://", {}, requests.exceptions.InvalidURL),
        (
            "https://example.com",
            {"headers": {"X": 1}},
            requests.exceptions.InvalidHeader,
        ),
        ("https://example.com", {"json": object()}, TypeError),
        ("https://example.com", {"hooks": {"invalid": lambda r: r}}, ValueError),
    ],
)
def test_prepare_request_raises_for_unpreparable_request(
    url: str,
    kwargs: dict[str, Any],
    error_type: type[Exception],
) -> None:
    """Test that `prepare_request` raises the error that `requests` would."""

    with raises(error_type):
        prepare_request("GET", url, **kwargs)
