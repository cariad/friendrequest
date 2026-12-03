from contextlib import suppress
from io import BytesIO
from typing import Any
from unittest.mock import Mock, patch

import requests
from pytest import mark, raises

from friendrequest import FriendRequest, MissedCalls, UnexpectedRequest
from friendrequest.call import Call


def test_assert_all_called_after_every_call() -> None:
    """Test that `assert_all_called` passes when every expected call was made."""

    fr = FriendRequest()
    fr.expect.host("example.com")
    fr.expect.get("/first")
    fr.expect.post("/second")

    fr.get("https://example.com/first")
    fr.post("https://example.com/second")

    fr.assert_all_called()


def test_assert_all_called_can_repeat() -> None:
    """Test that `assert_all_called` doesn't change state, so it can be repeated."""

    fr = FriendRequest()
    fr.expect.host("example.com")
    fr.expect.get("/first")

    with raises(MissedCalls) as first:
        fr.assert_all_called()

    with raises(MissedCalls) as second:
        fr.assert_all_called()

    assert str(second.value) == str(first.value)

    fr.get("https://example.com/first")
    fr.assert_all_called()


def test_assert_all_called_with_no_calls_expected() -> None:
    """Test that `assert_all_called` passes when no calls were ever expected."""

    FriendRequest().assert_all_called()


def test_assert_all_called_with_one_missed() -> None:
    """Test that `assert_all_called` raises for one missed call."""

    fr = FriendRequest()
    fr.expect.host("example.com")
    fr.expect.get("/first")
    fr.expect.delete("/second")

    fr.get("https://example.com/first")

    with raises(MissedCalls) as exception:
        fr.assert_all_called()

    expect = "1 expected call was never made:\n  DELETE https://example.com/second"

    assert exception.value.calls == (Call("DELETE", "https://example.com/second"),)
    assert str(exception.value) == expect


def test_assert_all_called_with_params() -> None:
    """Test that `assert_all_called` reports missed calls' query parameters."""

    fr = FriendRequest()
    fr.expect.host("api.bunny.net")
    fr.expect.get("/dnszone", params={"page": "1", "search": "cariad.engineering"})
    fr.expect.get("/dnszone", params={"page": "2", "search": "cariad.engineering"})

    fr.get(
        "https://api.bunny.net/dnszone",
        params={"page": "1", "search": "cariad.engineering"},
    )

    with raises(MissedCalls) as exception:
        fr.assert_all_called()

    expect = (
        "1 expected call was never made:\n"
        "  GET https://api.bunny.net/dnszone?page=2&search=cariad.engineering"
    )

    assert str(exception.value) == expect


def test_assert_all_called_with_several_missed() -> None:
    """Test that `assert_all_called` raises for several missed calls in order."""

    fr = FriendRequest()
    fr.expect.host("example.com")
    fr.expect.get("/first")
    fr.expect.put("/second")
    fr.expect.patch("/third")

    with raises(MissedCalls) as exception:
        fr.assert_all_called()

    expect = (
        "3 expected calls were never made:\n"
        "  GET https://example.com/first\n"
        "  PUT https://example.com/second\n"
        "  PATCH https://example.com/third"
    )

    assert str(exception.value) == expect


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

    fr = FriendRequest()

    with patch.object(fr, "request") as request:
        getattr(fr, function)(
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


def test_request_normalises_method_and_url() -> None:
    """Test that `request` reports the method and URL like `requests` normalises it."""

    with raises(UnexpectedRequest) as ex:
        FriendRequest().request(b"get", b"https://EXAMPLE.com")

    expect = "Unexpected GET https://example.com/: no more calls expected"

    assert str(ex.value) == expect


def test_request_prepares_request() -> None:
    """Test that `UnexpectedRequest` describes the request's parameters and headers."""

    with raises(UnexpectedRequest) as ex:
        FriendRequest().request(
            "GET",
            "https://example.com",
            headers={"X-Example": "1"},
            params={"a": "1"},
            timeout=5,
        )

    expect = "Unexpected GET https://example.com/?a=1: no more calls expected"

    assert str(ex.value) == expect
    assert isinstance(ex.value.request, requests.PreparedRequest)
    assert ex.value.request.headers["X-Example"] == "1"


def test_request_reraises_unpreparable_request() -> None:
    """Test that a request `requests` can't prepare raises the error `requests` does."""

    fr = FriendRequest()
    fr.expect.header("Authorization", "my-api-key")

    # The missing header isn't reported because the request can't be checked.
    with raises(requests.exceptions.MissingSchema):
        fr.request("GET", "example.com")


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

    with raises(AttributeError) as ex:
        getattr(FriendRequest(), name)

    expect = f"friendrequest doesn't support requests.{name} yet"

    assert str(ex.value) == expect
