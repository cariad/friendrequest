import requests
from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expectations import CallExpectations, HostExpectations
from friendrequest.expected_response import ExpectedResponse
from friendrequest.params import Params
from friendrequest.rules import GlobalRules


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
def test_call_normalises_method_and_url(
    name: str,
    method: str,
    path: str,
    params: Params | None,
    expect: Call,
) -> None:
    """Test that an expected call is normalised like a request's call."""

    rules = GlobalRules()

    HostExpectations(name, rules).call(method, path, params=params)

    assert rules.calls == [expect]


def test_call_records_calls_in_order_with_other_hosts() -> None:
    """Test that expected calls are recorded in order across every host."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).call("GET", "/a")
    HostExpectations("example.org", rules).call("GET", "/b")
    HostExpectations("example.com", rules).call("GET", "/c")

    expect = [
        Call("GET", "https://example.com/a"),
        Call("GET", "https://example.org/b"),
        Call("GET", "https://example.com/c"),
    ]

    assert rules.calls == expect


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
def test_call_rejects_path_without_leading_slash(path: str) -> None:
    """Test that a call can't be expected of anywhere but a path on this host."""

    rules = GlobalRules()

    with raises(ValueError) as ex:
        HostExpectations("example.com", rules).call("GET", path)

    assert str(ex.value) == f"expected path {path!r} to start with '/'"
    assert rules.calls == []


@mark.parametrize(
    "name",
    [
        "example.com:8443",
        "example.com/profile",
        "example.com?a=1",
        "example.com#a",
        "https://example.com",
        "user@example.com",
        "example.com@example.org",
        "bücher.example",
    ],
)
def test_rejects_name_that_is_not_only_a_host_name(name: str) -> None:
    """Test that a host can't be named with anything but a host name."""

    rules = GlobalRules()

    with raises(ValueError) as ex:
        HostExpectations(name, rules)

    assert str(ex.value) == f"expected {name!r} to be only a host name"
    assert rules.hosts == {}


@mark.parametrize(
    "name",
    [
        "",
        " example.com",
        "*.example.com",
    ],
)
def test_reraises_unpreparable_name(name: str) -> None:
    """Test that a name `requests` can't prepare raises the error `requests` does."""

    rules = GlobalRules()

    with raises(requests.exceptions.InvalidURL):
        HostExpectations(name, rules)

    assert rules.hosts == {}


def test_header_records_a_host_header() -> None:
    """Test that an expected header is recorded in the host's rules only."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).header("Authorization", "my-api-key")

    assert rules.headers == {}
    assert rules.hosts["example.com"].headers == {"Authorization": "my-api-key"}


def test_shares_rules_with_same_host_whatever_the_case() -> None:
    """Test that expectations of the same host name add to the same rules."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).header("Accept", "text/plain")
    HostExpectations("EXAMPLE.COM", rules).header("Authorization", "my-api-key")

    expect = {
        "Accept": "text/plain",
        "Authorization": "my-api-key",
    }

    assert len(rules.hosts) == 1
    assert rules.hosts["example.com"].headers == expect


def test_call_returns_expectations_of_the_recorded_call() -> None:
    """Test that the returned expectations record in the expected call."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).call("GET", "/a").with_response(status=404)

    expect = [
        Call(
            "GET",
            "https://example.com/a",
            response=ExpectedResponse(status=404),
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
def test_method_function_expects_call(function: str) -> None:
    """Test that each HTTP method function expects a call with its method."""

    rules = GlobalRules()
    host = HostExpectations("example.com", rules)

    expectations = getattr(host, function)("/a", params={"b": "c"})

    assert isinstance(expectations, CallExpectations)

    assert rules.calls == [
        Call(
            function.upper(),
            "https://example.com/a?b=c",
        ),
    ]


def test_method_function_rejects_path_without_leading_slash() -> None:
    """Test that an HTTP method function holds its path to the same rule as `call`."""

    rules = GlobalRules()

    with raises(ValueError):
        HostExpectations("example.com", rules).get("a")

    assert rules.calls == []
