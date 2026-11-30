from collections.abc import Mapping

from requests import PreparedRequest

from ..headers import normalise_header_value


def get_header_problems(
    request: PreparedRequest,
    headers: Mapping[str, str],
) -> list[str]:
    """
    Get the problems with a request's headers.

    Args:
        request: Request to interrogate.
        headers: Headers to expect.

    Returns:
        Human-readable problems in expectation order, or an empty list if the request's
        headers are expected.
    """

    problems: list[str] = []

    for expect_name, expect_value in headers.items():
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

    return problems
