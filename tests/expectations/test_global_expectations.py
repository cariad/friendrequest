from friendrequest.expectations import GlobalExpectations
from friendrequest.rules import GlobalRules


def test_header_records_a_global_header() -> None:
    """Test that an expected header is recorded in the rules."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.header("Authorization", "my-api-key")

    assert rules.headers == {"Authorization": "my-api-key"}
