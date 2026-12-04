from json import dumps
from typing import Any

from .expected_body import ExpectedBody
from .expected_response import ExpectedResponse
from .status import status_allows_body

NO_JSON: Any = object()
"""Stands in for a missing `json` argument, because `None` means JSON `null`."""


def describe_body(
    *,
    body: str | None = None,
    json: Any = NO_JSON,
) -> ExpectedBody | None:
    """
    Build the body that a test expects a call to be made with.

    The body is encoded here, when the test sets up the call, and not later when the
    request is made. That way a body that can't be encoded fails the test's own setup
    instead of raising inside the code under test, and changing the original object
    afterwards doesn't change the expectation.

    Args:
        body: Plain text body, or `None` for no plain text body. An empty string
            expects no body.
        json: JSON-serialisable body, or `NO_JSON` for no JSON body. `None` is JSON
            `null`.

    Returns:
        The expected body, or `None` if neither `body` nor `json` is described, so
        the call can have any body.

    Raises:
        TypeError: The body isn't a string, or the JSON body isn't
            JSON-serialisable.
        ValueError: Both `body` and `json` are described, or the JSON body isn't
            JSON-serialisable.
    """

    if body is not None and json is not NO_JSON:
        raise ValueError("can't expect a call with both `body` and `json`")

    if body is not None:
        if not isinstance(body, str):
            msg = f"expected call `body` must be a str, not {type(body).__name__}"
            raise TypeError(msg)

        return ExpectedBody(body.encode())

    if json is not NO_JSON:
        # `requests` refuses to send NaN or infinity as JSON, and NaN never equals
        # itself, so a body with either could never be expected.
        content = dumps(json, allow_nan=False).encode()
        return ExpectedBody(content, json=True)

    return None


def describe_exception(
    describer: str,
    exception: Exception | type[Exception],
) -> Exception:
    """
    Get the exception that a test wants an expected call to raise.

    The exception is checked here, when the test sets up the call, and not later when
    the request is made. That way something that can't be raised fails the test's own
    setup instead of raising a confusing error inside the code under test.

    Only an `Exception` is accepted, so that `UnexpectedRequest` stays the only
    exception from a request that the code under test can't catch by accident.

    Args:
        describer: Name of the function that the test called, to use in error messages.
        exception: Exception to raise, or an exception class to make one from with no
            arguments.

    Returns:
        The same exception, or the exception made from the class.

    Raises:
        Exception: The exception class couldn't make an exception with no arguments.
            This is the error that it raised.
        TypeError: The exception isn't an `Exception` or a class of one.
    """

    if isinstance(exception, type) and issubclass(exception, Exception):
        return exception()

    # Check the type itself because a mock can pose as an instance of any class, but
    # it can't be raised.
    if not issubclass(type(exception), Exception):
        unexpected = exception if isinstance(exception, type) else type(exception)
        msg = f"{describer} `exception` must be an Exception, not {unexpected.__name__}"

        raise TypeError(msg)

    return exception


def describe_response(
    describer: str,
    *,
    body: str | None = None,
    json: Any = NO_JSON,
    status: int = 200,
) -> ExpectedResponse:
    """
    Build an expected response from the arguments that a test passed.

    The body is encoded here, when the test sets up the response, and not later when
    the request is made. That way a body that can't be encoded fails the test's own
    setup instead of raising inside the code under test, and changing the original
    object afterwards doesn't change the response.

    Args:
        describer: Name of the function that the test called, to use in error messages.
        body: Plain text body, or `None` for no plain text body.
        json: JSON-serialisable body, or `NO_JSON` for no JSON body. `None` is JSON
            `null`.
        status: HTTP status code.

    Returns:
        The expected response.

    Raises:
        TypeError: The body isn't a string, or the JSON body isn't
            JSON-serialisable.
        ValueError: Both `body` and `json` are described, the JSON body isn't
            JSON-serialisable, or a body that isn't empty is described for a status
            that can't have one.
    """

    if body is not None and json is not NO_JSON:
        msg = f"{describer} can't describe both `body` and `json`"
        raise ValueError(msg)

    if body is not None:
        if not isinstance(body, str):
            msg = f"{describer} `body` must be a str, not {type(body).__name__}"
            raise TypeError(msg)

        content = body.encode()
        content_type: str | None = "text/plain; charset=utf-8"

    elif json is not NO_JSON:
        content = dumps(json).encode()
        content_type = "application/json"

    else:
        content = b""
        content_type = None

    if content and not status_allows_body(status):
        msg = f"{describer} can't describe a body because a {status} response has none"
        raise ValueError(msg)

    return ExpectedResponse(
        content=content,
        content_type=content_type,
        status=status,
    )
