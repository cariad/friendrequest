from io import BytesIO
from typing import Any
from unittest.mock import patch

import pytest
import requests

from friendrequest import FriendRequest, UnexpectedRequest


def test_assert_no_unexpected_passes() -> None:
    """Test that `assert_no_unexpected` passes when no requests were made."""

    FriendRequest().assert_no_unexpected()


def test_assert_no_unexpected_raises_after_swallowed_requests() -> None:
    """Test that `assert_no_unexpected` reports requests whose errors were swallowed."""

    friend_request = FriendRequest()

    for url in ("https://example.com/a", "https://example.com/b"):
        try:
            friend_request.get(url)
        except Exception:  # noqa: BLE001, S110
            pass

    with pytest.raises(AssertionError) as raised:
        friend_request.assert_no_unexpected()

    expect = """Unexpected GET https://example.com/a: no matching expectation
Unexpected GET https://example.com/b: no matching expectation"""

    assert str(raised.value) == expect


def test_context_keeps_other_exceptions() -> None:
    """Test that another exception raised out of the context isn't hidden."""

    with (
        pytest.raises(AssertionError) as raised,
        FriendRequest() as friend_request,
    ):
        try:
            friend_request.get("https://example.com")
        except requests.RequestException:
            pass

        raise KeyError("downstream")

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect
    assert isinstance(raised.value.__context__, KeyError)


def test_context_passes_without_unexpected_requests() -> None:
    """Test that leaving the context passes when no unexpected requests were made."""

    with FriendRequest() as friend_request:
        assert isinstance(friend_request, FriendRequest)


def test_context_propagates_unexpected_request() -> None:
    """Test that an `UnexpectedRequest` raised out of the context isn't replaced."""

    with (
        pytest.raises(UnexpectedRequest) as raised,
        FriendRequest() as friend_request,
    ):
        friend_request.get("https://example.com")

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect
    assert raised.value.__context__ is None


def test_context_raises_after_swallowed_request() -> None:
    """Test that leaving the context reports requests whose errors were swallowed."""

    with (
        pytest.raises(AssertionError) as raised,
        FriendRequest() as friend_request,
    ):
        try:
            friend_request.get("https://example.com")
        except requests.RequestException:
            pass

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


def test_context_reports_swallowed_request_before_other_instance_request() -> None:
    """Test that another instance's `UnexpectedRequest` doesn't hide swallowed requests."""

    with (
        pytest.raises(AssertionError) as raised,
        FriendRequest() as friend_request,
    ):
        try:
            friend_request.get("https://example.com/a")
        except requests.RequestException:
            pass

        FriendRequest().get("https://example.com/b")

    expect_raised = "Unexpected GET https://example.com/a: no matching expectation"
    expect_context = "Unexpected GET https://example.com/b: no matching expectation"

    assert str(raised.value) == expect_raised

    assert isinstance(raised.value.__context__, UnexpectedRequest)
    assert str(raised.value.__context__) == expect_context


def test_context_reports_swallowed_requests_before_unexpected_request() -> None:
    """Test that a propagating `UnexpectedRequest` doesn't hide swallowed requests."""

    with (
        pytest.raises(AssertionError) as raised,
        FriendRequest() as friend_request,
    ):
        try:
            friend_request.get("https://example.com/a")
        except requests.RequestException:
            pass

        friend_request.get("https://example.com/b")

    expect = """Unexpected GET https://example.com/a: no matching expectation
Unexpected GET https://example.com/b: no matching expectation"""

    assert str(raised.value) == expect
    assert isinstance(raised.value.__context__, UnexpectedRequest)


def test_except_clause_catches_unexpected_request() -> None:
    """Test that code under test can handle unexpected requests as network failures."""

    requests_stand_in = FriendRequest()

    try:
        requests_stand_in.get("https://example.com")
    except requests_stand_in.exceptions.ConnectionError:
        handled = True
    else:
        handled = False

    assert handled

    with pytest.raises(AssertionError) as raised:
        requests_stand_in.assert_no_unexpected()

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


@pytest.mark.parametrize(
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
    """Test that attributes `FriendRequest` doesn't define are forwarded to `requests`."""

    assert getattr(FriendRequest(), name) is getattr(requests, name)


@pytest.mark.parametrize(
    ("function", "method", "args", "expect"),
    [
        ("get", "GET", ({"a": 1},), {"params": {"a": 1}}),
        ("patch", "PATCH", ("body",), {"data": "body"}),
        ("post", "POST", ("body", {"a": 1}), {"data": "body", "json": {"a": 1}}),
        ("put", "PUT", ("body",), {"data": "body"}),
    ],
)
def test_function_accepts_positional_arguments(
    function: str,
    method: str,
    args: tuple[Any, ...],
    expect: dict[str, Any],
) -> None:
    """Test that HTTP method functions accept the same positional arguments as `requests`."""

    friend_request = FriendRequest()

    with patch.object(friend_request, "request") as request:
        getattr(friend_request, function)(
            "https://example.com",
            *args,
        )

    request.assert_called_once_with(
        method,
        "https://example.com",
        **expect,
    )


@pytest.mark.parametrize(
    ("function", "method", "defaults"),
    [
        ("delete", "DELETE", {}),
        ("get", "GET", {"params": None}),
        ("head", "HEAD", {}),
        ("options", "OPTIONS", {}),
        ("patch", "PATCH", {"data": None}),
        ("post", "POST", {"data": None, "json": None}),
        ("put", "PUT", {"data": None}),
    ],
)
def test_function_calls_request(
    function: str,
    method: str,
    defaults: dict[str, Any],
) -> None:
    """Test that each HTTP method function calls `request`."""

    friend_request = FriendRequest()

    with patch.object(friend_request, "request") as request:
        getattr(friend_request, function)(
            "https://example.com",
            foo="bar",
        )

    request.assert_called_once_with(
        method,
        "https://example.com",
        **defaults,
        foo="bar",
    )


def test_missing_attribute_raises() -> None:
    """Test that attributes that `requests` doesn't have raise an attribute error."""

    with pytest.raises(AttributeError):
        _ = FriendRequest().not_a_requests_attribute


@pytest.mark.parametrize(
    "method",
    [
        "get",
        b"GET",
        b"get",
    ],
)
def test_request_normalises_method(method: str | bytes) -> None:
    """Test that `request` reports the method like `requests` normalises it."""

    with pytest.raises(UnexpectedRequest) as raised:
        FriendRequest().request(method, "https://example.com")

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


def test_request_prepares_request() -> None:
    """Test that `UnexpectedRequest` describes the request's parameters and headers."""

    with pytest.raises(UnexpectedRequest) as raised:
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


def test_request_does_not_call_auth() -> None:
    """Test that an unexpected request doesn't run the code under test's auth."""

    called = False

    def auth(request: requests.PreparedRequest) -> requests.PreparedRequest:
        nonlocal called
        called = True
        return request

    with pytest.raises(UnexpectedRequest):
        FriendRequest().request(
            "GET",
            "https://example.com",
            auth=auth,
        )

    assert not called


def test_request_does_not_read_files() -> None:
    """Test that an unexpected upload leaves the code under test's files unread."""

    file = BytesIO(b"example")

    with pytest.raises(UnexpectedRequest):
        FriendRequest().request(
            "POST",
            "https://example.com",
            files={"file": file},
        )

    assert file.tell() == 0


@pytest.mark.parametrize(
    ("url", "kwargs"),
    [
        ("example.com", {}),
        ("https://", {}),
        ("https://example.com", {"json": object()}),
        (
            "https://example.com",
            {
                "hooks": {
                    "invalid": lambda r: r,
                },
            },
        ),
    ],
)
def test_request_records_unpreparable_request(
    url: str,
    kwargs: dict[str, Any],
) -> None:
    """Test that a request `requests` can't prepare is still raised and recorded."""

    friend_request = FriendRequest()

    with pytest.raises(UnexpectedRequest) as raised:
        friend_request.request("GET", url, **kwargs)

    expect = f"Unexpected GET {url}: no matching expectation"

    assert str(raised.value) == expect
    assert isinstance(raised.value.request, requests.Request)

    with pytest.raises(AssertionError) as asserted:
        friend_request.assert_no_unexpected()

    assert str(asserted.value) == expect


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com",
        b"https://example.com",
    ],
)
def test_request_raises(url: str | bytes) -> None:
    """Test that `request` raises `UnexpectedRequest` for an unexpected request."""

    with pytest.raises(UnexpectedRequest) as raised:
        FriendRequest().request("GET", url)

    expect = "Unexpected GET https://example.com/: no matching expectation"

    assert str(raised.value) == expect


@pytest.mark.parametrize(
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

    with pytest.raises(AttributeError) as raised:
        getattr(FriendRequest(), name)

    expect = f"friendrequest doesn't support requests.{name} yet"

    assert str(raised.value) == expect
