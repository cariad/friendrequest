from json import JSONDecodeError
from typing import Any
from unittest.mock import Mock

import requests
from pytest import mark, raises

from friendrequest import UnexpectedRequest
from friendrequest.describe import describe_body, describe_exception, describe_response
from friendrequest.expected_body import ExpectedBody
from friendrequest.expected_response import ExpectedResponse
from tests.request_helpers import make_request


@mark.parametrize(
    "exception",
    [
        Exception,
        ValueError,
        requests.ReadTimeout,
        requests.exceptions.SSLError,
    ],
)
def test_describe_exception_makes_exception_from_class(
    exception: type[Exception],
) -> None:
    """Test that an exception class makes an exception with no arguments."""

    actual = describe_exception("foo", exception)

    assert (type(actual), actual.args) == (exception, ())


@mark.parametrize(
    ("exception", "name"),
    [
        (KeyboardInterrupt(), "KeyboardInterrupt"),
        (SystemExit(), "SystemExit"),
        (UnexpectedRequest(make_request(), "foo"), "UnexpectedRequest"),
    ],
)
def test_describe_exception_rejects_base_exception(
    exception: BaseException,
    name: str,
) -> None:
    """Test that an exception the code under test can't catch is rejected."""

    with raises(TypeError) as ex:
        describe_exception("foo", exception)  # type: ignore[arg-type]

    assert str(ex.value) == f"foo `exception` must be an Exception, not {name}"


@mark.parametrize(
    ("exception", "name"),
    [
        (BaseException, "BaseException"),
        (KeyboardInterrupt, "KeyboardInterrupt"),
        (SystemExit, "SystemExit"),
        (UnexpectedRequest, "UnexpectedRequest"),
    ],
)
def test_describe_exception_rejects_base_exception_class(
    exception: type[BaseException],
    name: str,
) -> None:
    """Test that a class of exception the code under test can't catch is rejected."""

    with raises(TypeError) as ex:
        describe_exception("foo", exception)  # type: ignore[arg-type]

    assert str(ex.value) == f"foo `exception` must be an Exception, not {name}"


def test_describe_exception_rejects_mock() -> None:
    """Test that a mock that poses as an exception is rejected."""

    exception = Mock(spec=Exception)

    with raises(TypeError) as ex:
        describe_exception("foo", exception)

    assert str(ex.value) == "foo `exception` must be an Exception, not Mock"


@mark.parametrize(
    ("exception", "name"),
    [
        (None, "NoneType"),
        ("foo", "str"),
        (int, "int"),
        (lambda: ValueError("foo"), "function"),
    ],
)
def test_describe_exception_rejects_non_exception(exception: Any, name: str) -> None:
    """Test that something that isn't an exception is rejected."""

    with raises(TypeError) as ex:
        describe_exception("foo", exception)

    assert str(ex.value) == f"foo `exception` must be an Exception, not {name}"


def test_describe_exception_reraises_error_from_class() -> None:
    """Test that a class that needs arguments raises its own error when described."""

    with raises(TypeError) as ex:
        describe_exception("foo", JSONDecodeError)

    assert "missing 3 required positional arguments" in str(ex.value)


def test_describe_exception_returns_exception() -> None:
    """Test that an exception that can be raised is returned as it is."""

    exception = ValueError("foo")

    assert describe_exception("foo", exception) is exception


def test_describe_response_defaults() -> None:
    """Test that a response described with nothing is a 200 with no body."""

    assert describe_response("foo") == ExpectedResponse()


def test_describe_response_names_describer_in_errors() -> None:
    """Test that errors name the function the response was described with."""

    with raises(ValueError) as both:
        describe_response("foo", body="bar", json={})

    with raises(TypeError) as not_str:
        describe_response("foo", body=1)  # type: ignore[arg-type]

    with raises(ValueError) as no_body:
        describe_response("foo", json={}, status=204)

    expect_no_body = "foo can't describe a body because a 204 response has none"

    assert str(both.value) == "foo can't describe both `body` and `json`"
    assert str(not_str.value) == "foo `body` must be a str, not int"
    assert str(no_body.value) == expect_no_body


def test_describe_body_defaults() -> None:
    """Test that a body described with nothing expects any body."""

    assert describe_body() is None


@mark.parametrize(
    ("body", "expect"),
    [
        ("foo", ExpectedBody(b"foo")),
        ("wörld", ExpectedBody("wörld".encode())),
        ("", ExpectedBody(b"")),
    ],
)
def test_describe_body_encodes_text(body: str, expect: ExpectedBody) -> None:
    """Test that a plain text body is encoded as UTF-8."""

    actual = describe_body(body=body)

    assert actual == expect


@mark.parametrize(
    ("json", "expect"),
    [
        ({"a": 1}, ExpectedBody(b'{"a": 1}', json=True)),
        ([], ExpectedBody(b"[]", json=True)),
        (None, ExpectedBody(b"null", json=True)),
        (False, ExpectedBody(b"false", json=True)),
        ("", ExpectedBody(b'""', json=True)),
        # Encoded just like `requests` would, so tuples are arrays and keys are text.
        ({1: (2, 3)}, ExpectedBody(b'{"1": [2, 3]}', json=True)),
    ],
)
def test_describe_body_encodes_json(json: Any, expect: ExpectedBody) -> None:
    """Test that a JSON body is encoded as JSON."""

    actual = describe_body(json=json)

    assert actual == expect


def test_describe_body_copies_json() -> None:
    """Test that changing a JSON body after it's described doesn't change it."""

    json = {"a": [1]}
    actual = describe_body(json=json)

    json["a"].append(2)

    expect = ExpectedBody(
        b'{"a": [1]}',
        json=True,
    )

    assert actual == expect


@mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_describe_body_rejects_json_that_requests_refuses(value: float) -> None:
    """Test that a JSON body that `requests` wouldn't send is rejected."""

    with raises(ValueError) as ex:
        describe_body(json={"a": value})

    assert "Out of range float values are not JSON compliant" in str(ex.value)


def test_describe_body_rejects_json_that_is_not_serialisable() -> None:
    """Test that a JSON body that can't be encoded is rejected."""

    with raises(TypeError) as ex:
        describe_body(json={"a": object()})

    assert str(ex.value) == "Object of type object is not JSON serializable"


def test_describe_body_rejects_body_and_json() -> None:
    """Test that a body can't be described as both plain text and JSON."""

    with raises(ValueError) as ex:
        describe_body(body="foo", json={})

    assert str(ex.value) == "can't expect a call with both `body` and `json`"


@mark.parametrize(
    ("body", "name"),
    [
        (b"foo", "bytes"),
        ({"a": 1}, "dict"),
    ],
)
def test_describe_body_rejects_body_that_is_not_str(body: Any, name: str) -> None:
    """Test that a plain text body must be a string."""

    with raises(TypeError) as ex:
        describe_body(body=body)

    assert str(ex.value) == f"expected call `body` must be a str, not {name}"
