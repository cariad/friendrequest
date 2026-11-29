from typing import TypeVar

T = TypeVar("T")


def normalise_header_name(name: object) -> str:
    """
    Normalise a header name.

    Args:
        name: Header name.

    Returns:
        Normalised header name.
    """

    if isinstance(name, bytes):
        return name.decode("latin-1")

    return str(name)


def normalise_header_value(value: bytes | T) -> str | T:
    """
    Normalise a header value.

    Args:
        value: Header value.

    Returns:
        Normalised header value.
    """

    if isinstance(value, bytes):
        return value.decode("latin-1")

    return value
