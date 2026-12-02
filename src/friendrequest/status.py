def status_allows_body(status: int) -> bool:
    """
    Check whether a response with an HTTP status code can have a body.

    Args:
        status: HTTP status code.

    Returns:
        `False` for informational statuses that have no body, otherwise `True`.
    """

    return not (100 <= status < 200 or status in (204, 304))
