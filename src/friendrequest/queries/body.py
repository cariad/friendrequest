from collections.abc import Iterator
from json import dumps, loads
from typing import Any

from requests import PreparedRequest

from ..expected_body import ExpectedBody

_READ_SIZE = 8192
"""
Most to read from a file-like body at once, as `http.client` does when sending one.
"""


def _describe_content(content: bytes) -> str:
    """
    Describe a body's content.

    Args:
        content: Encoded body.

    Returns:
        "no body" if the content is empty, otherwise the content decoded as UTF-8.
        Bytes that aren't UTF-8 are decoded as surrogate escapes, so they stay
        distinct.
    """

    if not content:
        return "no body"

    return repr(content.decode(errors="surrogateescape"))


def _describe_json(value: Any) -> str:
    """
    Describe a JSON value.

    Args:
        value: Decoded JSON value.

    Returns:
        The value encoded as JSON, with no whitespace other than `json.dumps` adds.
    """

    return dumps(value, ensure_ascii=False)


def _json_equal(a: Any, b: Any) -> bool:
    """
    Check whether two decoded JSON values are the same value.

    Objects are compared by their members in any order, and arrays by their items in
    order. Numbers are compared by value, so `1` is `1.0`, but a boolean is never a
    number even though Python's `True == 1`.

    Args:
        a: Decoded JSON value.
        b: Decoded JSON value.

    Returns:
        `True` if the values are the same, otherwise `False`.
    """

    if isinstance(a, bool) or isinstance(b, bool):
        return a is b

    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_json_equal(a[k], b[k]) for k in a)

    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_json_equal, a, b))

    return bool(a == b)


def _read_chunks(reader: Any) -> Iterator[bytes | str]:
    """
    Read a file-like body to the end.

    Args:
        reader: File-like body.

    Yields:
        Chunks of the body, as the reader returns them.
    """

    while chunk := reader.read(_READ_SIZE):
        yield chunk


def _read_body(body: Any) -> bytes:
    """
    Read a prepared request's body as it would go over the wire.

    A streamed body, like a file or a generator, is read to the end, just as sending
    the request would.

    Args:
        body: The prepared request's body.

    Returns:
        The encoded body. Empty for no body. Text is encoded as UTF-8, like `requests`
        does.
    """

    if body is None:
        return b""

    if isinstance(body, str):
        return body.encode()

    if isinstance(body, (bytes, bytearray, memoryview)):
        return bytes(body)

    chunks = _read_chunks(body) if hasattr(body, "read") else body

    return b"".join(
        [chunk.encode() if isinstance(chunk, str) else bytes(chunk) for chunk in chunks]
    )


def get_body_problems(
    request: PreparedRequest,
    expect: ExpectedBody | None,
) -> list[str]:
    """
    Get the problems with a request's body.

    The body is compared as it would go over the wire, whichever `requests` argument
    carried it. A JSON body is compared as a value, so key order and whitespace don't
    matter. A plain text body is compared exactly.

    Args:
        request: Request to interrogate.
        expect: Body to expect, or `None` to accept any body.

    Returns:
        Human-readable problems, or an empty list if the request's body is expected.
    """

    if expect is None:
        return []

    actual = _read_body(request.body)

    if not expect.json:
        if actual == expect.content:
            return []

        expected = _describe_content(expect.content)

        if expect.content:
            expected = f"body {expected}"

        return [f"expected {expected} but saw {_describe_content(actual)}"]

    expect_value = loads(expect.content)
    prefix = f"expected JSON body {_describe_json(expect_value)} but saw"

    if not actual:
        return [f"{prefix} no body"]

    try:
        actual_value = loads(actual)

    except ValueError:
        return [f"{prefix} {_describe_content(actual)}, which isn't JSON"]

    if _json_equal(actual_value, expect_value):
        return []

    return [f"{prefix} {_describe_json(actual_value)}"]
