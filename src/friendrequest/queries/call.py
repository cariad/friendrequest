from collections.abc import Sequence

from requests import PreparedRequest

from ..call import Call


def get_call_problems(
    request: PreparedRequest,
    calls: Sequence[Call],
) -> list[str]:
    """
    Get the problems with a request as the next expected call.

    Args:
        request: Request to interrogate.
        calls: Remaining calls to expect, in order.

    Returns:
        Human-readable problems, or an empty list if the request is the next expected
        call.
    """

    if not calls:
        return ["no more calls expected"]

    expect = calls[0]

    if (request.method, request.url) != (expect.method, expect.url):
        return [f"expected {expect.method} {expect.url} next"]

    return []
