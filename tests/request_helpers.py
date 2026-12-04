from collections.abc import Mapping
from typing import Any

import requests


def make_request(
    data: Any = None,
    headers: Mapping[Any, str | bytes] | None = None,
    json: Any = None,
    method: str = "GET",
    url: str = "https://example.com",
) -> requests.PreparedRequest:
    """
    Make a prepared request.

    Args:
        data: Body of the request, as `requests.request` accepts it.
        headers: Headers to set on the request.
        json: JSON-serialisable body of the request.
        method: HTTP method of the request.
        url: URL of the request.

    Returns:
        A prepared request.
    """

    request = requests.Request(
        data=data,
        headers=headers,
        json=json,
        method=method,
        url=url,
    )

    return request.prepare()
