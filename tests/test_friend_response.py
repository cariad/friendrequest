from json import JSONDecodeError
from pickle import dumps, loads
from unittest.mock import patch

import requests
from pytest import mark, raises

from friendrequest.expected_response import ExpectedResponse
from friendrequest.response import make_response
from tests.request_helpers import make_request


def test_json_explains_missing_body() -> None:
    """Test that decoding a response with no body explains how to describe one."""

    request = make_request(method="POST", url="https://example.com/users?page=2")
    response = make_response(request, ExpectedResponse())

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    expect = (
        "friendrequest: there's no JSON to decode because the response to POST "
        "https://example.com/users?page=2 has no body. Give this call one with "
        "`.with_response(json=...)`, or set a default for every call with "
        "`default_response(json=...)`."
    )

    assert ex.value.__notes__ == [expect]


def test_json_explains_missing_body_of_described_response() -> None:
    """Test that a response described with no body isn't told to add a default."""

    response = make_response(
        make_request(url="https://example.com/a"),
        ExpectedResponse(status=404),
        described=True,
    )

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    expect = (
        "friendrequest: there's no JSON to decode because the response to GET "
        "https://example.com/a has no body. Give it one with "
        "`.with_response(json=...)`."
    )

    assert ex.value.__notes__ == [expect]


@mark.parametrize("read", ["close", "raw"])
def test_json_does_not_explain_body_that_was_already_read(read: str) -> None:
    """Test that a streamed body that's gone isn't explained as a missing body."""

    response = make_response(
        make_request(),
        ExpectedResponse(content=b"[1]"),
        stream=True,
    )

    if read == "raw":
        assert response.raw.read() == b"[1]"
    else:
        response.close()

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    assert not hasattr(ex.value, "__notes__")


def test_json_explains_any_value_error() -> None:
    """Test that the error an older `requests` raises is explained and reraised."""

    response = make_response(make_request(), ExpectedResponse())
    error = ValueError("No JSON object could be decoded")

    with (
        patch.object(requests.Response, "json", side_effect=error),
        raises(ValueError) as ex,
    ):
        response.json()

    assert ex.value is error
    assert len(error.__notes__) == 1


def test_json_explains_missing_body_of_head() -> None:
    """Test that decoding a response to a HEAD request explains it has no body."""

    response = make_response(
        make_request(method="HEAD"),
        ExpectedResponse(content=b"{}", status=204),
    )

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    expect = (
        "friendrequest: there's no JSON to decode because a response to a HEAD "
        "request never has a body."
    )

    assert ex.value.__notes__ == [expect]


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
def test_json_explains_missing_body_of_status(status: int) -> None:
    """Test that decoding a response whose status has no body explains that."""

    response = make_response(make_request(), ExpectedResponse(status=status))

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    expect = (
        f"friendrequest: there's no JSON to decode because a {status} response "
        "never has a body."
    )

    assert ex.value.__notes__ == [expect]


def test_json_error_is_the_one_requests_raises() -> None:
    """Test that the explained error is unchanged for the code under test."""

    response = make_response(make_request(), ExpectedResponse())

    real = requests.Response()
    real._content = b""

    with raises(requests.JSONDecodeError) as expect:
        real.json()

    with raises(requests.JSONDecodeError) as actual:
        response.json()

    assert type(actual.value) is type(expect.value)
    assert str(actual.value) == str(expect.value)
    assert actual.value.args == expect.value.args
    assert isinstance(actual.value, JSONDecodeError)
    assert isinstance(actual.value, requests.RequestException)
    assert isinstance(actual.value, ValueError)


@mark.parametrize("content", [b"<html>", b" ", b"\n"])
def test_json_does_not_explain_invalid_body(content: bytes) -> None:
    """Test that decoding a body that isn't JSON isn't explained as a missing body."""

    response = make_response(make_request(), ExpectedResponse(content=content))

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    assert not hasattr(ex.value, "__notes__")


def test_json_passes_arguments_on() -> None:
    """Test that decoding passes its arguments on to the decoder."""

    response = make_response(make_request(), ExpectedResponse(content=b"[1.5]"))

    assert response.json(parse_float=str) == ["1.5"]


def test_pickled_response_still_explains_missing_body() -> None:
    """Test that a response explains its missing body after it's pickled twice."""

    response = make_response(make_request(method="HEAD"), ExpectedResponse())

    with raises(requests.JSONDecodeError) as ex:
        loads(dumps(loads(dumps(response)))).json()

    expect = (
        "friendrequest: there's no JSON to decode because a response to a HEAD "
        "request never has a body."
    )

    assert ex.value.__notes__ == [expect]


def test_pickled_response_with_body_still_decodes() -> None:
    """Test that a response with a body has no reason to note after it's pickled."""

    response = make_response(make_request(), ExpectedResponse(content=b"[1]"))

    copy = loads(dumps(response))

    assert copy.json() == [1]
    assert copy.no_body_reason is None
