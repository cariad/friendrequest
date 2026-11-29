from collections.abc import Mapping
from typing import Any

import requests


def make_request(
    headers: Mapping[Any, str | bytes] | None = None,
) -> requests.PreparedRequest:
    """
    Make a prepared GET request to https://example.com/.

    Args:
        headers: Headers to set on the request.

    Returns:
        A prepared GET request to https://example.com/.
    """

    request = requests.Request(
        method="GET",
        url="https://example.com",
        headers=headers,
    )

    return request.prepare()
