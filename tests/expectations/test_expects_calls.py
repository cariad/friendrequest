from collections.abc import Callable
from typing import Any, TypeAlias

from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expectations import (
    CallExpectations,
    ExpectsCalls,
    GlobalExpectations,
    HostExpectations,
)
from friendrequest.expected_body import ExpectedBody
from friendrequest.expected_response import ExpectedResponse
from friendrequest.params import Params
from friendrequest.rules import GlobalRules

Level: TypeAlias = Callable[[str, GlobalRules], ExpectsCalls]
"""Gets expectations that calls to a named host can be expected of."""


def host_level(name: str, rules: GlobalRules) -> ExpectsCalls:
    """
    Get a host's expectations, to expect calls of that host.

    Args:
        name: Host name.
        rules: Rules to record the expectations in.

    Returns:
        The host's expectations.
    """

    return HostExpectations(name, rules)


def root_level(name: str, rules: GlobalRules) -> ExpectsCalls:
    """
    Get global expectations with one expected host, to expect calls without a host.

    Args:
        name: Host name.
        rules: Rules to record the expectations in.

    Returns:
        The global expectations.
    """

    expectations = GlobalExpectations(rules)
    expectations.host(name)

    return expectations


at_each_level = mark.parametrize("level", [host_level, root_level])
"""Runs a test with calls expected of a host and with calls expected without one."""


@mark.parametrize(
    ("name", "method", "path", "params", "expect"),
    [
        (
            "example.com",
            "GET",
            "/a",
            None,
            Call("GET", "https://example.com/a"),
        ),
        (
            "example.com",
            "post",
            "/",
            None,
            Call("POST", "https://example.com/"),
        ),
        (
            "EXAMPLE.com",
            "GET",
            "/A",
            None,
            Call("GET", "https://example.com/A"),
        ),
        (
            "example.com",
            "GET",
            "/a",
            {},
            Call("GET", "https://example.com/a"),
        ),
        (
            "example.com",
            "GET",
            "/a b?c=d",
            None,
            Call("GET", "https://example.com/a%20b?c=d"),
        ),
        (
            "example.com",
            "GET",
            "/a",
            {"b": "c d", "e": 1, "f": 1.5, "g": ["h", 2]},
            Call("GET", "https://example.com/a?b=c+d&e=1&f=1.5&g=h&g=2"),
        ),
        # Query parameters add to any in the path, like a request's do.
        (
            "example.com",
            "GET",
            "/a?b=c",
            {"b": "d", "e": "f"},
            Call("GET", "https://example.com/a?b=c&b=d&e=f"),
        ),
    ],
)
@at_each_level
def test_call_normalises_method_and_url(
    level: Level,
    name: str,
    method: str,
    path: str,
    params: Params | None,
    expect: Call,
) -> None:
    """Test that an expected call is normalised like a request's call."""

    rules = GlobalRules()

    level(name, rules).call(method, path, params=params)

    assert rules.calls == [expect]


@mark.parametrize(
    "path",
    [
        "",
        "profile",
        "https://example.org/profile",
        ".org/profile",
        "@example.org/profile",
    ],
)
@at_each_level
def test_call_rejects_path_without_leading_slash(level: Level, path: str) -> None:
    """Test that a call can't be expected of anywhere but a path on the host."""

    rules = GlobalRules()

    with raises(ValueError) as ex:
        level("example.com", rules).call("GET", path)

    assert str(ex.value) == f"expected path {path!r} to start with '/'"
    assert rules.calls == []
    assert rules.hosts_locked is False


@at_each_level
def test_call_returns_expectations_of_the_recorded_call(level: Level) -> None:
    """Test that the returned expectations record in the expected call."""

    rules = GlobalRules()

    level("example.com", rules).call("GET", "/a").with_response(status=404)

    expect = [
        Call(
            "GET",
            "https://example.com/a",
            effect=ExpectedResponse(status=404),
        ),
    ]

    assert rules.calls == expect


@mark.parametrize(
    "function",
    [
        "delete",
        "get",
        "head",
        "options",
        "patch",
        "post",
        "put",
    ],
)
@at_each_level
def test_method_function_expects_call(level: Level, function: str) -> None:
    """Test that each HTTP method function expects a call with its method."""

    rules = GlobalRules()
    expectations = level("example.com", rules)

    actual = getattr(expectations, function)("/a", params={"b": "c"})

    assert isinstance(actual, CallExpectations)

    assert rules.calls == [
        Call(
            function.upper(),
            "https://example.com/a?b=c",
        ),
    ]


@at_each_level
def test_method_function_rejects_path_without_leading_slash(level: Level) -> None:
    """Test that an HTTP method function holds its path to the same rule as `call`."""

    rules = GlobalRules()

    with raises(ValueError):
        level("example.com", rules).get("a")

    assert rules.calls == []


@mark.parametrize(
    ("kwargs", "body"),
    [
        ({}, None),
        ({"body": "foo"}, ExpectedBody(b"foo")),
        ({"body": ""}, ExpectedBody(b"")),
        ({"json": {"a": 1}}, ExpectedBody(b'{"a": 1}', json=True)),
        ({"json": None}, ExpectedBody(b"null", json=True)),
    ],
)
@at_each_level
def test_call_records_body(
    level: Level,
    kwargs: dict[str, Any],
    body: ExpectedBody | None,
) -> None:
    """Test that an expected call records the body it's expected with."""

    rules = GlobalRules()

    level("example.com", rules).call("POST", "/a", **kwargs)

    expect = [
        Call(
            "POST",
            "https://example.com/a",
            body=body,
        ),
    ]

    assert rules.calls == expect


@mark.parametrize(
    ("kwargs", "error"),
    [
        ({"body": "foo", "json": {}}, ValueError),
        ({"body": b"foo"}, TypeError),
        ({"json": {"a": float("nan")}}, ValueError),
        ({"json": {"a": object()}}, TypeError),
    ],
)
@at_each_level
def test_call_rejected_for_its_body_is_not_recorded(
    level: Level,
    kwargs: dict[str, Any],
    error: type[Exception],
) -> None:
    """Test that a call with a body that can't be expected changes nothing."""

    rules = GlobalRules()
    expectations = level("example.com", rules)

    with raises(error):
        expectations.call("POST", "/a", **kwargs)

    assert rules.calls == []
    assert rules.hosts_locked is False


@mark.parametrize(
    "function",
    [
        "delete",
        "get",
        "head",
        "options",
        "patch",
        "post",
        "put",
    ],
)
@mark.parametrize(
    ("kwargs", "body"),
    [
        (
            {
                "body": "foo",
            },
            ExpectedBody(
                b"foo",
            ),
        ),
        (
            {
                "json": [1],
            },
            ExpectedBody(
                b"[1]",
                json=True,
            ),
        ),
    ],
)
@at_each_level
def test_method_function_expects_body(
    level: Level,
    function: str,
    kwargs: dict[str, Any],
    body: ExpectedBody,
) -> None:
    """Test that each HTTP method function expects a call with its body."""

    rules = GlobalRules()

    getattr(level("example.com", rules), function)("/a", **kwargs)

    expect = [
        Call(
            function.upper(),
            "https://example.com/a",
            body=body,
        ),
    ]

    assert rules.calls == expect
