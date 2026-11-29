from collections.abc import Mapping
from typing import Any

import requests


def make_request(
    headers: Mapping[Any, str | bytes] | None = None,
    prepare: bool = False,
) -> requests.Request | requests.PreparedRequest:
    """
    Make a GET request to https://example.com.

    Args:
        headers: Headers to set on the request.
        prepare: Whether to return a prepared or unprepared request.

    Returns:
        A GET request to https://example.com.
    """

    request = requests.Request(
        method="GET",
        url="https://example.com",
        headers=headers,
    )

    return request.prepare() if prepare else request
