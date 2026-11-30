from urllib.parse import urlsplit

from requests import PreparedRequest

from ..exceptions import UnexpectedRequest
from ..rules import GlobalRules
from .call import get_call_problems
from .headers import get_header_problems


def assert_request_is_expected(
    request: PreparedRequest,
    rules: GlobalRules,
) -> None:
    """
    Assert that a request is expected.

    A request is checked as the next expected call only if its headers are expected.

    Args:
        request: Request to interrogate.
        rules: Rules to hold the request to.

    Raises:
        UnexpectedRequest: The request is unexpected.
    """

    host = urlsplit(str(request.url)).hostname or ""

    problems = get_header_problems(
        request,
        rules.gather_headers(host),
    ) or get_call_problems(
        request,
        rules.calls,
    )

    if problems:
        raise UnexpectedRequest(request, "; ".join(problems))
