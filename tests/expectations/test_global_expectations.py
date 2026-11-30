from friendrequest.expectations import GlobalExpectations
from friendrequest.rules import GlobalRules


def test_header_records_a_global_header() -> None:
    """Test that an expected header is recorded in the rules."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.header("Authorization", "my-api-key")

    assert rules.headers == {"Authorization": "my-api-key"}


def test_host_records_a_host_header() -> None:
    """Test that a host's expected header is recorded in the host's rules."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com").header("Authorization", "my-api-key")

    assert rules.headers == {}
    assert rules.hosts["example.com"].headers == {"Authorization": "my-api-key"}


def test_host_reuses_a_hosts_rules() -> None:
    """Test that getting a host again adds to its existing rules."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com").header("Accept", "text/plain")
    expectations.host("EXAMPLE.COM").header("Authorization", "my-api-key")

    assert len(rules.hosts) == 1

    assert rules.hosts["example.com"].headers == {
        "Accept": "text/plain",
        "Authorization": "my-api-key",
    }
