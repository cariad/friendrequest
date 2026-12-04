from collections.abc import Sequence

from requests import PreparedRequest

from ..call import Call
from ..params import split_params
from .body import get_body_problems
from .params import get_param_problems


def get_call_problems(
    request: PreparedRequest,
    calls: Sequence[Call],
) -> list[str]:
    """
    Get the problems with a request as the next expected call.

    A request's query parameters and body are checked only if its method and the rest
    of its URL are the next expected call's.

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

    actual_url, actual_params = split_params(str(request.url))
    expect_url, expect_params = split_params(expect.url)

    if (request.method, actual_url) != (expect.method, expect_url):
        return [f"expected {expect.method} {expect.url} next"]

    return [
        *get_param_problems(actual_params, expect_params),
        *get_body_problems(request, expect.body),
    ]
