from collections.abc import Mapping
from typing import Any

import requests


def make_request(
    headers: Mapping[Any, str | bytes] | None = None,
    url: str = "https://example.com",
    method: str = "GET",
) -> requests.PreparedRequest:
    """
    Make a prepared request.

    Args:
        headers: Headers to set on the request.
        url: URL of the request.
        method: HTTP method of the request.

    Returns:
        A prepared request.
    """

    request = requests.Request(
        method=method,
        url=url,
        headers=headers,
    )

    return request.prepare()
