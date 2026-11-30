from typing import Any

from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expectations import CallExpectations
from friendrequest.expected_response import ExpectedResponse


def make_call() -> Call:
    """
    Make a GET call to https://example.com/.

    Returns:
        A call.
    """

    return Call("GET", "https://example.com/")


def test_with_response_defaults() -> None:
    """Test that a response described with no arguments is the default response."""

    call = make_call()

    CallExpectations(call).with_response()

    assert call == make_call()
    assert call.response == ExpectedResponse(content=b"", status=200)


@mark.parametrize(
    ("body", "expect"),
    [
        ({"foo": "bar"}, b'{"foo": "bar"}'),
        ({}, b"{}"),
        (None, b"null"),
        ([1, 2], b"[1, 2]"),
        ("foo", b'"foo"'),
        ({"foo": "bär"}, b'{"foo": "b\\u00e4r"}'),
    ],
)
def test_with_response_encodes_body(body: Any, expect: bytes) -> None:
    """Test that a described body is recorded as JSON."""

    call = make_call()

    CallExpectations(call).with_response(body=body)

    assert call.response == ExpectedResponse(content=expect)


def test_with_response_ignores_later_changes_to_body() -> None:
    """Test that changing a body after describing it doesn't change the response."""

    body = {"foo": "bar"}
    call = make_call()

    CallExpectations(call).with_response(body=body)
    body["foo"] = "baz"

    assert call.response.content == b'{"foo": "bar"}'


def test_with_response_records_status() -> None:
    """Test that a described status is recorded with the default body."""

    call = make_call()

    CallExpectations(call).with_response(status=404)

    assert call.response == ExpectedResponse(status=404)


@mark.parametrize(
    ("body", "error_type"),
    [
        ({"foo": {1, 2}}, TypeError),
        (b"foo", TypeError),
    ],
)
def test_with_response_rejects_unserialisable_body(
    body: Any,
    error_type: type[Exception],
) -> None:
    """Test that a body that can't be JSON-encoded is rejected when it's described."""

    call = make_call()

    with raises(error_type):
        CallExpectations(call).with_response(body=body, status=404)

    assert call.response == ExpectedResponse()


def test_with_response_rejects_circular_body() -> None:
    """Test that a body that refers to itself is rejected when it's described."""

    body: dict[str, Any] = {}
    body["self"] = body
    call = make_call()

    with raises(ValueError):
        CallExpectations(call).with_response(body=body)

    assert call.response == ExpectedResponse()


def test_with_response_twice_replaces_response() -> None:
    """Test that describing a response again replaces the whole description."""

    call = make_call()
    expectations = CallExpectations(call)

    expectations.with_response(status=404)
    expectations.with_response(body={"foo": "bar"})

    assert call.response == ExpectedResponse(content=b'{"foo": "bar"}', status=200)
