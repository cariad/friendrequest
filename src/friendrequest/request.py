from typing import Any

import requests

from .auth import get_basic_auth

_REQUEST_ARGUMENTS = {
    "cookies",
    "data",
    "headers",
    "hooks",
    "json",
    "params",
}
"""
`requests.request` arguments that describe the request, so are passed to
`requests.Request`.

`auth` is left out because preparing a request calls the authentication handler, which
could send real requests (to fetch a token, for example).

HTTP Basic authentication only sets a header, so `prepare_request` passes it on after
`get_basic_auth` rejects any other `auth` argument.

`files` is left out because preparing a request reads the files to the end, so the code
under test couldn't retry the upload.
"""


def prepare_request(
    method: str | bytes,
    url: str | bytes,
    **kwargs: Any,
) -> requests.PreparedRequest:
    """
    Prepare the request that `requests.request` would send, without any side effects.

    Preparing normalises the method, URL and headers and applies HTTP Basic
    authentication, just as `requests` would before sending.

    Args:
        method: HTTP method.
        url: URL of the request.
        **kwargs: Any other arguments that `requests.request` accepts.

    Returns:
        The prepared request.

    Raises:
        requests.RequestException: `requests` couldn't prepare the request.
        TypeError: `requests` couldn't prepare the request.
        ValueError: `requests` couldn't prepare the request.
    """

    request = requests.Request(
        auth=get_basic_auth(kwargs.get("auth")),
        method=method,
        url=url,
        **{k: v for k, v in kwargs.items() if k in _REQUEST_ARGUMENTS},
    )

    return request.prepare()
