import requests
from pytest import mark, raises

from friendrequest.expected_response import ExpectedResponse
from friendrequest.response import make_response
from tests.request_helpers import make_request


def test_make_response_content() -> None:
    """Test that `make_response` gives the expected content and content type."""

    expected = ExpectedResponse(
        content=b'{"foo": "b\\u00e4r"}',
        content_type="application/json",
    )

    response = make_response(make_request(), expected)

    assert response.content == b'{"foo": "b\\u00e4r"}'
    assert response.text == '{"foo": "b\\u00e4r"}'
    assert response.json() == {"foo": "bär"}
    assert response.encoding == "utf-8"
    assert response.headers == {"content-type": "application/json"}


def test_make_response_plain_text() -> None:
    """Test that `make_response` gives plain text content as UTF-8 text."""

    expected = ExpectedResponse(
        content="bär".encode(),
        content_type="text/plain; charset=utf-8",
    )

    response = make_response(make_request(), expected)

    assert response.text == "bär"
    assert response.headers == {
        "content-type": "text/plain; charset=utf-8",
    }


def test_make_response_without_content_type() -> None:
    """Test that `make_response` gives no content type when none is expected."""

    response = make_response(make_request(), ExpectedResponse(content=b"foo"))

    assert response.content == b"foo"
    assert response.headers == {}


def test_make_response_content_is_already_read() -> None:
    """Test that `make_response` reads the content like an unstreamed request."""

    response = make_response(make_request(), ExpectedResponse(content=b"[1, 2]"))

    assert response.raw.read() == b""
    assert list(response.iter_content(4)) == [b"[1, ", b"2]"]
    assert list(response.iter_content(4)) == [b"[1, ", b"2]"]
    assert list(response.iter_lines()) == [b"[1, 2]"]


def test_make_response_content_survives_closing() -> None:
    """Test that the content can be read after the response is closed."""

    expected = ExpectedResponse(content=b"null")

    with make_response(make_request(), expected) as response:
        pass

    assert response.json() is None


def test_make_response_default() -> None:
    """Test that `make_response` makes a 200 response with no body."""

    response = make_response(make_request(), ExpectedResponse())

    assert response.status_code == 200
    assert response.reason == "OK"
    assert response.ok
    assert response.content == b""
    assert response.headers == {}

    response.raise_for_status()


@mark.parametrize(
    ("status", "expect"),
    [
        (404, "404 Client Error: Not Found for url: https://example.com/"),
        (500, "500 Server Error: Internal Server Error for url: https://example.com/"),
    ],
)
def test_make_response_error_status(status: int, expect: str) -> None:
    """Test that `make_response` makes a response that raises for an error status."""

    response = make_response(make_request(), ExpectedResponse(status=status))

    assert response.status_code == status
    assert not response.ok

    with raises(requests.HTTPError) as ex:
        response.raise_for_status()

    assert str(ex.value) == expect
    assert ex.value.response is response


def test_make_response_describes_request() -> None:
    """Test that `make_response` records the request and its URL."""

    request = make_request(url="https://example.com/profile")

    response = make_response(request, ExpectedResponse())

    assert response.request is request
    assert response.url == "https://example.com/profile"


def test_make_response_does_not_share_content() -> None:
    """Test that responses made from the same expectation are read independently."""

    expected = ExpectedResponse(content=b"null")

    a = make_response(make_request(), expected)
    b = make_response(make_request(), expected)

    assert a.json() is None
    assert b.json() is None


def test_make_response_unknown_status() -> None:
    """Test that `make_response` gives a status it doesn't know an empty reason."""

    response = make_response(make_request(), ExpectedResponse(status=299))

    assert response.reason == ""
    assert response.ok
