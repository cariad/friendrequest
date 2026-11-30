def normalise_header_value(value: str | bytes) -> str:
    """
    Normalise a header value to a string.

    Args:
        value: Header value.

    Returns:
        The header value, with bytes decoded as Latin-1 like `requests` does.
    """

    if isinstance(value, bytes):
        return value.decode("latin-1")

    return value
