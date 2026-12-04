from collections.abc import Iterator
from io import BytesIO, StringIO
from typing import Any

from pytest import mark

from friendrequest.expected_body import ExpectedBody
from friendrequest.queries import get_body_problems
from tests.request_helpers import make_request
from tests.short_reader import ShortReader


def generate_chunks() -> Iterator[bytes | str]:
    """
    Generate a body in chunks, like a streamed upload.

    Yields:
        Chunks of a JSON body, as bytes and as text.
    """

    yield b'{"a": '
    yield "1}"


@mark.parametrize(
    "kwargs",
    [
        {},
        {"data": "foo"},
        {"data": b"\xff"},
        {"json": {"a": 1}},
    ],
)
def test_any_body_is_expected_when_none_is_described(kwargs: dict[str, Any]) -> None:
    """Test that a call that doesn't describe a body accepts any body."""

    request = make_request(**kwargs)
    actual = get_body_problems(request, None)

    assert actual == []


@mark.parametrize(
    "kwargs",
    [
        {"json": {"a": 1, "b": [True, None]}},
        {"data": '{"a":1,"b":[true,null]}'},
        {"data": b'{\n  "b": [true, null],\n  "a": 1\n}'},
        # Numbers are compared by value.
        {"data": '{"a": 1.0, "b": [true, null]}'},
        # JSON can be encoded as any UTF, like `json.loads` accepts.
        {"data": '{"a": 1, "b": [true, null]}'.encode("utf-16")},
        {"data": BytesIO(b'{"a": 1, "b": [true, null]}')},
        {"data": StringIO('{"a": 1, "b": [true, null]}')},
        {
            "data": ShortReader(b'{"a": 1, "b": [true, null]}'),
        },
    ],
)
def test_json_body_is_compared_as_a_value(kwargs: dict[str, Any]) -> None:
    """Test that a JSON body is expected however it's sent and formatted."""

    body = ExpectedBody(
        b'{"a": 1, "b": [true, null]}',
        json=True,
    )

    request = make_request(**kwargs)
    actual = get_body_problems(request, body)

    assert actual == []


def test_json_body_from_generator_is_compared() -> None:
    """Test that a streamed JSON body is read and compared."""

    body = ExpectedBody(
        b'{"a": 1}',
        json=True,
    )

    request = make_request(data=generate_chunks())
    actual = get_body_problems(request, body)

    assert actual == []


def test_json_null_body_is_expected() -> None:
    """Test that a JSON `null` body is a body, not the absence of one."""

    body = ExpectedBody(
        b"null",
        json=True,
    )

    request = make_request(data="null")
    actual = get_body_problems(request, body)

    assert actual == []


@mark.parametrize(
    ("kwargs", "expect"),
    [
        (
            {"json": {"a": 2}},
            'expected JSON body {"a": 1} but saw {"a": 2}',
        ),
        (
            {"json": {"a": 1, "b": 2}},
            'expected JSON body {"a": 1} but saw {"a": 1, "b": 2}',
        ),
        (
            {"json": {"a": "1"}},
            'expected JSON body {"a": 1} but saw {"a": "1"}',
        ),
        (
            {"json": [{"a": 1}]},
            'expected JSON body {"a": 1} but saw [{"a": 1}]',
        ),
        (
            {"data": '{"a": 1, "a": 2}'},
            'expected JSON body {"a": 1} but saw {"a": 2}',
        ),
    ],
)
def test_json_body_mismatch(kwargs: dict[str, Any], expect: str) -> None:
    """Test that a JSON body that isn't the expected value is a problem."""

    body = ExpectedBody(
        b'{"a": 1}',
        json=True,
    )

    request = make_request(**kwargs)
    actual = get_body_problems(request, body)

    assert actual == [expect]


@mark.parametrize(
    ("content", "data", "expect"),
    [
        # A boolean isn't a number, even though Python's `True == 1`.
        (b"true", "1", "expected JSON body true but saw 1"),
        (b"[1]", "[true]", "expected JSON body [1] but saw [true]"),
        (b"false", "0", "expected JSON body false but saw 0"),
        (b"0", "false", "expected JSON body 0 but saw false"),
        (b"null", "0", "expected JSON body null but saw 0"),
        # Array items are compared in order.
        (b"[1, 2]", "[2, 1]", "expected JSON body [1, 2] but saw [2, 1]"),
        (b"[1, 2]", "[1, 2, 3]", "expected JSON body [1, 2] but saw [1, 2, 3]"),
        (b"{}", "[]", "expected JSON body {} but saw []"),
        (b'"a"', '"A"', 'expected JSON body "a" but saw "A"'),
        (b'"\\u00e9"', '"e"', 'expected JSON body "é" but saw "e"'),
        # NaN is never the same value as anything, including itself.
        (b"1", "NaN", "expected JSON body 1 but saw NaN"),
    ],
)
def test_json_value_mismatch(
    content: bytes,
    data: str,
    expect: str,
) -> None:
    """Test that JSON values are compared strictly by type and value."""

    body = ExpectedBody(
        content,
        json=True,
    )

    request = make_request(data=data)
    actual = get_body_problems(request, body)

    assert actual == [expect]


@mark.parametrize(
    "kwargs",
    [
        {},
        {"data": ""},
        {"data": b""},
        {"json": None},
    ],
)
def test_json_body_missing(kwargs: dict[str, Any]) -> None:
    """Test that a request without a body is a problem when JSON is expected."""

    body = ExpectedBody(
        b'{"a": 1}',
        json=True,
    )

    request = make_request(**kwargs)
    actual = get_body_problems(request, body)

    expect = 'expected JSON body {"a": 1} but saw no body'

    assert actual == [expect]


@mark.parametrize(
    ("data", "expect"),
    [
        (
            "a=1",
            "expected JSON body 1 but saw 'a=1', which isn't JSON",
        ),
        (
            {"a": 1},
            "expected JSON body 1 but saw 'a=1', which isn't JSON",
        ),
        (
            b"1\xff",
            "expected JSON body 1 but saw '1\\udcff', which isn't JSON",
        ),
    ],
)
def test_json_body_not_json(data: Any, expect: str) -> None:
    """Test that a body that isn't JSON is a problem when JSON is expected."""

    body = ExpectedBody(
        b"1",
        json=True,
    )

    request = make_request(data=data)
    actual = get_body_problems(request, body)

    assert actual == [expect]


@mark.parametrize(
    "kwargs",
    [
        {"data": "a=1&b=é"},
        {"data": "a=1&b=é".encode()},
        {"data": BytesIO("a=1&b=é".encode())},
        {
            "data": ShortReader("a=1&b=é".encode()),
        },
    ],
)
def test_text_body_is_expected(kwargs: dict[str, Any]) -> None:
    """Test that a plain text body is expected however it's sent."""

    content = "a=1&b=é".encode()
    body = ExpectedBody(content)

    request = make_request(**kwargs)
    actual = get_body_problems(request, body)

    assert actual == []


@mark.parametrize(
    "data",
    [
        {"a": "1", "b": "é"},
        [("a", "1"), ("b", "é")],
    ],
)
def test_form_body_is_compared_as_sent(data: Any) -> None:
    """Test that form data is compared as the encoded body that's sent."""

    body = ExpectedBody(b"a=1&b=%C3%A9")

    request = make_request(data=data)
    actual = get_body_problems(request, body)

    assert actual == []


@mark.parametrize(
    ("data", "expect"),
    [
        ("foo ", "expected body 'foo' but saw 'foo '"),
        ("Foo", "expected body 'foo' but saw 'Foo'"),
        ('"foo"', "expected body 'foo' but saw '\"foo\"'"),
        (b"foo\xff", "expected body 'foo' but saw 'foo\\udcff'"),
        (None, "expected body 'foo' but saw no body"),
    ],
)
def test_text_body_mismatch(data: Any, expect: str) -> None:
    """Test that a plain text body is compared exactly."""

    body = ExpectedBody(b"foo")

    request = make_request(data=data)
    actual = get_body_problems(request, body)

    assert actual == [expect]


def test_text_body_is_not_compared_as_json() -> None:
    """Test that an expected plain text body that's JSON is still compared exactly."""

    body = ExpectedBody(b'{"a": 1}')

    request = make_request(data='{"a":1}')
    actual = get_body_problems(request, body)

    expect = "expected body '{\"a\": 1}' but saw '{\"a\":1}'"

    assert actual == [expect]


@mark.parametrize(
    "kwargs",
    [
        {},
        {"data": ""},
        {"data": b""},
        {"data": {}},
        {"json": None},
    ],
)
def test_no_body_is_expected(kwargs: dict[str, Any]) -> None:
    """Test that an empty plain text body expects a request without a body."""

    body = ExpectedBody(b"")

    request = make_request(**kwargs)
    actual = get_body_problems(request, body)

    assert actual == []


def test_no_body_mismatch() -> None:
    """Test that a body is a problem when no body is expected."""

    body = ExpectedBody(b"")

    request = make_request(json={})
    actual = get_body_problems(request, body)

    expect = "expected no body but saw '{}'"

    assert actual == [expect]
