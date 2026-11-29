from requests import PreparedRequest, Request
from requests.structures import CaseInsensitiveDict

from ..exceptions import UnexpectedRequest
from ..headers import header_name


def assert_headers_are_expected(
    request: Request | PreparedRequest,
    headers: CaseInsensitiveDict[str],
) -> None:
    """
    Assert that a request's headers are expected.

    Args:
        request: Request to interrogate.
        headers: Headers to expect.

    Raises:
        UnexpectedRequest: The request is unexpected.
    """

    problems: list[str] = []

    # An unprepared request's headers are a case-sensitive dictionary, and its
    # names haven't been validated or converted to strings yet — so we'll take
    # care of that ourselves.
    #
    # We pass pairs rather than an intermediate dictionary so that when names
    # collide, the last value wins — just as it would when the request is
    # prepared.
    actual_headers = CaseInsensitiveDict(
        (header_name(k), v) for k, v in request.headers.items()
    )

    for expect_name, expect_value in headers.items():
        try:
            actual_value = actual_headers[expect_name]
        except KeyError:
            actual_names = ", ".join([repr(n) for n in actual_headers]) or "nothing"
            problems.append(f"expected header '{expect_name}' but saw {actual_names}")
            continue

        if actual_value == expect_value:
            continue

        problems.append(
            f"expected header '{expect_name}' value {expect_value!r} but saw {actual_value!r}",
        )

    if problems:
        raise UnexpectedRequest(request, "; ".join(problems))
