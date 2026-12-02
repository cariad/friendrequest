import requests
from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.expectations import HostExpectations
from friendrequest.expected_response import ExpectedResponse
from friendrequest.rules import GlobalRules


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


def test_default_response_records_json() -> None:
    """Test that a default JSON response is recorded in these rules only."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).default_response(json={})

    actual = rules.hosts["example.com"].response

    expect = ExpectedResponse(
        content=b"{}",
        content_type="application/json",
    )

    assert actual == expect
    assert rules.response is None


def test_default_response_records_body() -> None:
    """Test that a default plain text response is recorded."""

    rules = GlobalRules()

    HostExpectations("example.com", rules).default_response(body="foo")

    actual = rules.hosts["example.com"].response

    expect = ExpectedResponse(
        content=b"foo",
        content_type="text/plain; charset=utf-8",
    )

    assert actual == expect


def test_default_response_without_arguments_records_no_body() -> None:
    """Test that a default response described again with nothing has no body."""

    rules = GlobalRules()
    expectations = HostExpectations("example.com", rules)

    expectations.default_response(json={})
    expectations.default_response()

    assert rules.hosts["example.com"].response == ExpectedResponse()


def test_default_response_rejects_body_and_json() -> None:
    """Test that a default response can't describe both kinds of body."""

    rules = GlobalRules()

    with raises(ValueError) as ex:
        HostExpectations("example.com", rules).default_response(body="foo", json={})

    assert str(ex.value) == "default_response can't describe both `body` and `json`"
    assert rules.hosts["example.com"].response is None


def test_default_response_does_not_accept_status() -> None:
    """Test that a default response can't describe a status."""

    rules = GlobalRules()

    with raises(TypeError):
        HostExpectations("example.com", rules).default_response(status=404)  # type: ignore[call-arg]
