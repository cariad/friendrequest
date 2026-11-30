from http.client import responses
from io import BytesIO

import requests
from urllib3 import HTTPResponse

from .expected_response import ExpectedResponse


def make_response(
    request: requests.PreparedRequest,
    expected: ExpectedResponse,
    *,
    stream: bool = False,
) -> requests.Response:
    """
    Make the response that `requests.request` would return for an expected call.

    Args:
        request: Request to respond to.
        expected: Response to make.
        stream: Leave the content unread, like `requests` does when asked to stream.

    Returns:
        The response, with its content already read unless it's streamed.
    """

    response = requests.Response()
    response.encoding = "utf-8"

    if expected.content:
        response.headers["Content-Type"] = "application/json"

    response.raw = HTTPResponse(
        body=BytesIO(expected.content),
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
