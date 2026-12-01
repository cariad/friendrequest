from collections.abc import Mapping, Sequence
from typing import TypeAlias
from urllib.parse import parse_qsl, urlsplit

ParamValue: TypeAlias = str | int | float
"""A query parameter value, encoded like `requests` does."""

Params: TypeAlias = Mapping[str, ParamValue | Sequence[ParamValue]]
"""Query parameters by name. A sequence of values repeats the parameter."""


def split_params(url: str) -> tuple[str, dict[str, list[str]]]:
    """
    Split a URL's query parameters from the rest of the URL.

    Args:
        url: URL to split.

    Returns:
        The URL without its query, and the decoded values of each query parameter by
        name. Values are in the order they appear, and blank values are kept. Bytes
        that aren't UTF-8 are decoded as surrogate escapes, so they stay distinct.
    """

    parts = urlsplit(url)
    params: dict[str, list[str]] = {}

    pairs = parse_qsl(
        parts.query,
        errors="surrogateescape",
        keep_blank_values=True,
    )

    for name, value in pairs:
        params.setdefault(name, []).append(value)

    return parts._replace(query="").geturl(), params
