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


def test_with_exception_makes_exception_from_class() -> None:
    """Test that a described exception class is recorded as an exception."""

    call = make_call()

    CallExpectations(call).with_exception(ValueError)

    assert isinstance(call.effect, ValueError)


def test_with_exception_records_exception() -> None:
    """Test that a described exception is recorded as it is."""

    call = make_call()
    exception = ValueError("foo")

    CallExpectations(call).with_exception(exception)

    assert call.effect is exception


def test_with_exception_rejected_leaves_exception() -> None:
    """Test that an exception that's rejected doesn't replace a described exception."""

    call = make_call()
    expectations = CallExpectations(call)
    exception = ValueError("foo")

    expectations.with_exception(exception)

    with raises(TypeError):
        expectations.with_exception(KeyboardInterrupt)  # type: ignore[arg-type]

    assert call.effect is exception


@mark.parametrize(
    "exception",
    [
        KeyboardInterrupt,
        "foo",
        None,
        KeyboardInterrupt(),
    ],
)
def test_with_exception_rejects_unraisable(exception: Any) -> None:
    """Test that something the call can't raise is rejected when it's described."""

    call = make_call()
    expectations = CallExpectations(call)

    expectations.with_response(status=404)

    with raises(TypeError) as ex:
        expectations.with_exception(exception)

    assert str(ex.value).startswith("with_exception `exception` must be an Exception")
    assert call.effect == ExpectedResponse(status=404)


def test_with_exception_replaces_response() -> None:
    """Test that describing an exception replaces a described response."""

    call = make_call()
    expectations = CallExpectations(call)
    exception = ValueError("foo")

    expectations.with_response(status=404)
    expectations.with_exception(exception)

    assert call.effect is exception


def test_with_exception_twice_replaces_exception() -> None:
    """Test that describing an exception again replaces the first."""

    call = make_call()
    expectations = CallExpectations(call)
    exception = ValueError("bar")

    expectations.with_exception(ValueError("foo"))
    expectations.with_exception(exception)

    assert call.effect is exception


def test_with_response_replaces_exception() -> None:
    """Test that describing a response replaces a described exception."""

    call = make_call()
    expectations = CallExpectations(call)

    expectations.with_exception(ValueError("foo"))
    expectations.with_response(status=404)

    assert call.effect == ExpectedResponse(status=404)


def test_with_response_rejected_leaves_exception() -> None:
    """Test that a response that's rejected doesn't replace a described exception."""

    call = make_call()
    expectations = CallExpectations(call)
    exception = ValueError("foo")

    expectations.with_exception(exception)

    with raises(ValueError):
        expectations.with_response(body="foo", json={})

    assert call.effect is exception


def test_with_response_defaults() -> None:
    """Test that a response described with no arguments is a 200 with no body."""

    call = make_call()

    CallExpectations(call).with_response()

    assert call.effect == ExpectedResponse(content=b"", status=200)


@mark.parametrize(
    ("json", "expect"),
    [
        ({"foo": "bar"}, b'{"foo": "bar"}'),
        ({}, b"{}"),
        (None, b"null"),
        ([1, 2], b"[1, 2]"),
        ("foo", b'"foo"'),
        ({"foo": "bär"}, b'{"foo": "b\\u00e4r"}'),
    ],
)
def test_with_response_encodes_json(json: Any, expect: bytes) -> None:
    """Test that a described JSON body is recorded as JSON."""

    call = make_call()

    CallExpectations(call).with_response(json=json)

    assert call.effect == ExpectedResponse(
        content=expect,
        content_type="application/json",
    )


@mark.parametrize(
    ("body", "expect"),
    [
        ("foo", b"foo"),
        ("", b""),
        ("bär", "bär".encode()),
        ('{"foo": "bar"}', b'{"foo": "bar"}'),
    ],
)
def test_with_response_encodes_body(body: str, expect: bytes) -> None:
    """Test that a described plain text body is recorded as UTF-8 plain text."""

    call = make_call()

    CallExpectations(call).with_response(body=body)

    assert call.effect == ExpectedResponse(
        content=expect,
        content_type="text/plain; charset=utf-8",
    )


def test_with_response_ignores_later_changes_to_json() -> None:
    """Test that changing JSON after describing it doesn't change the response."""

    json = {"foo": "bar"}
    call = make_call()

    CallExpectations(call).with_response(json=json)
    json["foo"] = "baz"

    actual = call.effect

    expect = ExpectedResponse(
        content=b'{"foo": "bar"}',
        content_type="application/json",
    )

    assert actual == expect


def test_with_response_records_status() -> None:
    """Test that a described status is recorded with the default body."""

    call = make_call()

    CallExpectations(call).with_response(status=404)

    assert call.effect == ExpectedResponse(status=404)


@mark.parametrize(
    ("json", "error_type"),
    [
        ({"foo": {1, 2}}, TypeError),
        (b"foo", TypeError),
    ],
)
def test_with_response_rejects_unserialisable_json(
    json: Any,
    error_type: type[Exception],
) -> None:
    """Test that a body that can't be JSON-encoded is rejected when it's described."""

    call = make_call()

    with raises(error_type):
        CallExpectations(call).with_response(
            json=json,
            status=404,
        )

    assert call.effect is None


def test_with_response_rejects_circular_json() -> None:
    """Test that a JSON body that refers to itself is rejected when it's described."""

    json: dict[str, Any] = {}
    json["self"] = json
    call = make_call()

    with raises(ValueError):
        CallExpectations(call).with_response(json=json)

    assert call.effect is None


@mark.parametrize("body", [b"foo", 1, {"foo": "bar"}])
def test_with_response_rejects_non_string_body(body: Any) -> None:
    """Test that a plain text body that isn't a string is rejected."""

    call = make_call()

    with raises(TypeError) as ex:
        CallExpectations(call).with_response(
            body=body,
            status=404,
        )

    assert str(ex.value) == (
        f"with_response `body` must be a str, not {type(body).__name__}"
    )
    assert call.effect is None


@mark.parametrize("json", [None, {"foo": "bar"}])
def test_with_response_rejects_body_and_json(json: Any) -> None:
    """Test that describing both a plain text and a JSON body is rejected."""

    call = make_call()

    with raises(ValueError) as ex:
        CallExpectations(call).with_response(
            body="foo",
            json=json,
        )

    assert str(ex.value) == "with_response can't describe both `body` and `json`"
    assert call.effect is None


def test_with_response_twice_replaces_response() -> None:
    """Test that describing a response again replaces the whole description."""

    call = make_call()
    expectations = CallExpectations(call)

    expectations.with_response(status=404)
    expectations.with_response(json={"foo": "bar"})

    assert call.effect == ExpectedResponse(
        content=b'{"foo": "bar"}',
        content_type="application/json",
        status=200,
    )


@mark.parametrize(
    "status",
    [
        100,
        101,
        199,
        204,
        205,
        304,
    ],
)
@mark.parametrize(
    "described",
    [
        {"body": "foo"},
        {"json": {}},
        {"json": None},
    ],
)
def test_with_response_rejects_body_for_status_without_one(
    status: int,
    described: dict[str, Any],
) -> None:
    """Test that a body is rejected for a status that HTTP gives no body."""

    call = make_call()

    with raises(ValueError) as ex:
        CallExpectations(call).with_response(status=status, **described)

    actual = str(ex.value)

    expect = f"with_response can't describe a body because a {status} response has none"

    assert actual == expect
    assert call.effect is None


@mark.parametrize(
    "status",
    [
        100,
        204,
        205,
        304,
    ],
)
@mark.parametrize("described", [{}, {"body": ""}])
def test_with_response_accepts_status_without_body(
    status: int,
    described: dict[str, Any],
) -> None:
    """Test that a status that HTTP gives no body is accepted with no body."""

    call = make_call()

    CallExpectations(call).with_response(status=status, **described)

    assert isinstance(call.effect, ExpectedResponse)
    assert call.effect.content == b""
    assert call.effect.status == status


@mark.parametrize(
    "status",
    [
        200,
        201,
        203,
        206,
        300,
        303,
        305,
        404,
        500,
    ],
)
def test_with_response_accepts_body_for_other_statuses(status: int) -> None:
    """Test that a body is accepted for every status that can have one."""

    call = make_call()

    CallExpectations(call).with_response(json={}, status=status)

    actual = call.effect

    expect = ExpectedResponse(
        content=b"{}",
        content_type="application/json",
        status=status,
    )

    assert actual == expect
