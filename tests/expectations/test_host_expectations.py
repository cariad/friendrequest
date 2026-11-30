from friendrequest.expectations import HostExpectations
from friendrequest.rules import HostRules


def test_header_records_a_header() -> None:
    """Test that an expected header is recorded in the host's rules."""

    rules = HostRules()

    HostExpectations(rules).header("Authorization", "my-api-key")

    assert rules.headers == {"Authorization": "my-api-key"}
