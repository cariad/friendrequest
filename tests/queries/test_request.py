from pytest import mark, raises

from friendrequest import UnexpectedRequest
from friendrequest.call import Call
from friendrequest.queries import assert_request_is_expected
from friendrequest.rules import GlobalRules, HostRules
from tests.request_helpers import make_request


def make_rules() -> GlobalRules:
    """
    Make rules that expect a GET call to https://example.com/.

    Returns:
        Rules.
    """

    rules = GlobalRules()
    rules.calls.append(Call(method="GET", url="https://example.com/"))
    return rules


def test_does_not_change_the_rules() -> None:
    """Test that asserting a request doesn't use up its expected call."""

    rules = make_rules()

    assert_request_is_expected(make_request(), rules)
    assert_request_is_expected(make_request(), rules)


def test_header_problems_are_reported_before_call_problems() -> None:
    """Test that a request isn't checked as a call until its headers are expected."""

    rules = GlobalRules()
    rules.headers["Accept"] = "text/plain"
    rules.headers["Authorization"] = "my-api-key"

    request = make_request()

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(request, rules)

    expect = (
        "expected header 'Accept' but saw none; "
        "expected header 'Authorization' but saw none"
    )

    assert ex.value.problem == expect
    assert ex.value.request is request


@mark.parametrize(
    "url",
    [
        "https://example.com",
        "https://EXAMPLE.com",
        "https://example.com:8443/profile",
        "http://user@example.com",
    ],
)
def test_holds_request_to_its_hosts_headers(url: str) -> None:
    """Test that a request is held to the headers of its URL's host name."""

    rules = make_rules()
    rules.hosts["example.com"] = HostRules()
    rules.hosts["example.com"].headers["Authorization"] = "my-api-key"

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(make_request(url=url), rules)

    assert ex.value.problem == "expected header 'Authorization' but saw none"


def test_passes_with_expected_headers_and_call() -> None:
    """Test that a request with the expected headers and call is expected."""

    rules = make_rules()
    rules.headers["Authorization"] = "my-api-key"

    request = make_request(headers={"Authorization": "my-api-key"})

    assert_request_is_expected(request, rules)


def test_raises_with_call_problem() -> None:
    """Test that a request that isn't the next expected call is unexpected."""

    rules = make_rules()

    request = make_request(url="https://example.com/profile")

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(request, rules)

    assert ex.value.problem == "expected GET https://example.com/ next"
    assert ex.value.request is request


def test_request_without_host_name_is_held_to_global_rules_only() -> None:
    """Test that a request without a host name isn't held to any host's rules."""

    rules = make_rules()
    rules.hosts["None"] = HostRules()
    rules.hosts["None"].headers["Authorization"] = "my-api-key"

    request = make_request(url="mailto:me@example.com")

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(request, rules)

    assert ex.value.problem == "expected GET https://example.com/ next"
