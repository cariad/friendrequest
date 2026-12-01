from collections.abc import Mapping, Sequence


def _describe(values: Sequence[str]) -> str:
    """
    Describe a query parameter's values.

    Args:
        values: Values of the query parameter.

    Returns:
        The only value, or the list of every value of a repeated parameter.
    """

    return repr(values[0]) if len(values) == 1 else repr(list(values))


def get_param_problems(
    actual: Mapping[str, Sequence[str]],
    expect: Mapping[str, Sequence[str]],
) -> list[str]:
    """
    Get the problems with a request's query parameters.

    The parameters must be exactly the expected ones. Parameters can be in any order,
    but a repeated parameter's values must be in the expected order.

    Args:
        actual: Values of each of the request's query parameters by name.
        expect: Values of each query parameter to expect by name.

    Returns:
        Human-readable problems in expectation order then with any unexpected
        parameters, or an empty list if the request's query parameters are expected.
    """

    problems: list[str] = []

    for name, expect_values in expect.items():
        if name not in actual:
            actual_names = ", ".join([repr(n) for n in actual]) or "none"

            problems.append(
                f"expected query parameter {name!r} but saw {actual_names}",
            )

            continue

        actual_values = actual[name]

        if list(actual_values) == list(expect_values):
            continue

        noun = "value" if len(expect_values) == 1 else "values"

        problems.append(
            f"expected query parameter {name!r} {noun} {_describe(expect_values)} "
            f"but saw {_describe(actual_values)}",
        )

    problems.extend(
        [f"unexpected query parameter {n!r}" for n in actual if n not in expect],
    )

    return problems
