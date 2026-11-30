from friendrequest.rules import GlobalRules


def test_gather_headers_includes_global_headers() -> None:
    """Test that `gather_headers` includes the global headers."""

    rules = GlobalRules()
    rules.headers["Authorization"] = "my-api-key"

    actual = rules.gather_headers()
    expect = {"Authorization": "my-api-key"}

    assert actual == expect
