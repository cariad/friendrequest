from http.client import responses
from io import BytesIO

import requests
from urllib3 import HTTPResponse

from .expected_response import ExpectedResponse
from .friend_response import FriendResponse
from .status import status_allows_body


def get_no_body_reason(
    request: requests.PreparedRequest,
    expected: ExpectedResponse,
    *,
    described: bool = False,
) -> str | None:
    """
    Explain why the response to a call has no body.

    Args:
        request: Request to respond to.
        expected: Response to make.
        described: Whether the test set this call's response with `with_response`.

    Returns:
        An explanation for the test's author. `None` if the response has a body.
    """

    if request.method == "HEAD":
        reason = "a response to a HEAD request never has a body"

    elif not status_allows_body(expected.status):
        reason = f"a {expected.status} response never has a body"

    elif expected.content:
        return None

    elif described:
        reason = (
            f"the response to {request.method} {request.url} has no body. Give it "
            "one with `.with_response(json=...)`"
        )

    else:
        reason = (
            f"the response to {request.method} {request.url} has no body. Give "
            "this call one with `.with_response(json=...)`, or set a default for "
            "every call with `default_response(json=...)`"
        )

    return f"friendrequest: there's no JSON to decode because {reason}."


def make_response(
    request: requests.PreparedRequest,
    expected: ExpectedResponse,
    *,
    described: bool = False,
    stream: bool = False,
) -> requests.Response:
    """
    Make the response that `requests.request` would return for an expected call.

    Args:
        request: Request to respond to.
        expected: Response to make.
        described: Whether the test set this call's response with `with_response`.
        stream: Leave the content unread, like `requests` does when asked to stream.

    Returns:
        The response, with its content already read unless it's streamed. A response
        to a HEAD request has the expected headers but no body, like a real one.
    """

    response = FriendResponse()
    response.encoding = "utf-8"
    response.no_body_reason = get_no_body_reason(request, expected, described=described)

    if expected.content_type is not None:
        response.headers["Content-Type"] = expected.content_type

    content = b"" if request.method == "HEAD" else expected.content

    response.raw = HTTPResponse(
        body=BytesIO(content),
        headers=response.headers,
        preload_content=False,
        status=expected.status,
    )

    response.reason = responses.get(expected.status, "")
    response.request = request
    response.status_code = expected.status
    response.url = str(request.url)

    # Read the content now, like `requests` does unless it's asked to stream, so the
    # response can still be read after it's closed.
    if not stream:
        _ = response.content

    return response
