from pytest import raises

from friendrequest import UnexpectedRequest
from friendrequest.queries import assert_request_is_expected
from friendrequest.rules import GlobalRules, HostRules
from tests.request_helpers import make_request


def test_passes_without_rules() -> None:
    """Test that any request is expected when there are no rules."""

    rules = GlobalRules()

    request = make_request({"Accept": "text/plain"})

    assert_request_is_expected(request, rules)


def test_passes_with_expected_header() -> None:
    """Test that a request with an expected header is expected."""

    rules = GlobalRules()
    rules.headers["Authorization"] = "my-api-key"

    request = make_request({"authorization": "my-api-key"})

    assert_request_is_expected(request, rules)


def test_raises_without_expected_header() -> None:
    """Test that a request without an expected header is unexpected."""

    rules = GlobalRules()
    rules.headers["Authorization"] = "my-api-key"

    request = make_request()

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(request, rules)

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect


def test_raises_without_expected_host_header() -> None:
    """Test that a request without its host's expected header is unexpected."""

    rules = GlobalRules()
    rules.hosts["example.com"] = HostRules()
    rules.hosts["example.com"].headers["Authorization"] = "my-api-key"

    request = make_request()

    with raises(UnexpectedRequest) as ex:
        assert_request_is_expected(request, rules)

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect


def test_passes_without_another_hosts_header() -> None:
    """Test that a request isn't held to another host's expected headers."""

    rules = GlobalRules()
    rules.hosts["example.org"] = HostRules()
    rules.hosts["example.org"].headers["Authorization"] = "my-api-key"

    request = make_request()
    assert_request_is_expected(request, rules)
