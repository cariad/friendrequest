from requests import PreparedRequest

from ..rules import GlobalRules
from .headers import assert_headers_are_expected


def assert_request_is_expected(
    request: PreparedRequest,
    rules: GlobalRules,
) -> None:
    """
    Assert that a request is expected.

    Args:
        request: Request to interrogate.
        rules: Rules to hold the request to.

    Raises:
        UnexpectedRequest: The request is unexpected.
    """

    headers = rules.gather_headers()
    assert_headers_are_expected(request, headers)
