def header_name(name: object) -> str:
    """
    Convert a header name to a string.

    Args:
        name: Header name.

    Returns:
        The header name as a string.
    """

    if isinstance(name, bytes):
        return name.decode("latin-1")

    return str(name)
