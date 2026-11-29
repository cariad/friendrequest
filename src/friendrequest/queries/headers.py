from collections.abc import Mapping

from requests import PreparedRequest

from ..exceptions import UnexpectedRequest
from ..headers import normalise_header_name, normalise_header_value


def assert_headers_are_expected(
    request: PreparedRequest,
    headers: Mapping[str, str | bytes],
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

    for expect_name, expect_value in headers.items():
        expect_name = normalise_header_name(expect_name)
        expect_value = normalise_header_value(expect_value)

        try:
            actual_value = normalise_header_value(request.headers[expect_name])
        except KeyError:
            actual_names = ", ".join([repr(n) for n in request.headers]) or "none"
            problems.append(f"expected header '{expect_name}' but saw {actual_names}")
            continue

        if actual_value == expect_value:
            continue

        problems.append(
            f"expected header '{expect_name}' value {expect_value!r} "
            f"but saw {actual_value!r}",
        )

    if problems:
        raise UnexpectedRequest(request, "; ".join(problems))
