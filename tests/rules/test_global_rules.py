from friendrequest.expected_response import ExpectedResponse
from friendrequest.rules import GlobalRules, HostRules


def test_gather_headers_includes_global_headers() -> None:
    """Test that `gather_headers` includes the global headers."""

    rules = GlobalRules()
    rules.headers["Authorization"] = "my-api-key"

    actual = rules.gather_headers("example.com")
    expect = {"Authorization": "my-api-key"}

    assert actual == expect


def test_gather_headers_includes_host_headers() -> None:
    """Test that `gather_headers` includes a host's headers."""

    rules = GlobalRules()

    rules.headers["Accept"] = "text/plain"

    rules.hosts["example.com"] = HostRules()
    rules.hosts["example.com"].headers["Authorization"] = "my-api-key"

    actual = rules.gather_headers("example.com")

    expect = {
        "Accept": "text/plain",
        "Authorization": "my-api-key",
    }

    assert actual == expect


def test_gather_headers_prefers_host_headers() -> None:
    """Test that `gather_headers` gives precedence to hosts over global headers."""

    rules = GlobalRules()

    rules.headers["Authorization"] = "global-api-key"

    rules.hosts["example.com"] = HostRules()
    rules.hosts["example.com"].headers["authorization"] = "host-api-key"

    actual = rules.gather_headers("example.com")
    expect = {"Authorization": "host-api-key"}

    assert actual == expect


def test_gather_headers_excludes_other_hosts_headers() -> None:
    """Test that `gather_headers` leaves out the headers of other hosts."""

    rules = GlobalRules()

    rules.hosts["example.org"] = HostRules()
    rules.hosts["example.org"].headers["Authorization"] = "my-api-key"

    assert rules.gather_headers("example.com") == {}


def test_gather_headers_ignores_host_name_case() -> None:
    """Test that `gather_headers` matches hostnames case-insensitively."""

    rules = GlobalRules()

    rules.hosts["Example.com"] = HostRules()
    rules.hosts["Example.com"].headers["Authorization"] = "my-api-key"

    actual = rules.gather_headers("example.com")
    expect = {"Authorization": "my-api-key"}

    assert actual == expect


def test_gather_headers_does_not_change_the_rules() -> None:
    """Test that `gather_headers` does not change the rules."""

    rules = GlobalRules()

    rules.hosts["example.com"] = HostRules()
    rules.hosts["example.com"].headers["Authorization"] = "my-api-key"

    rules.gather_headers("example.com")

    assert rules.headers == {}


def test_gather_response_defaults_to_no_body() -> None:
    """Test that `gather_response` gives a response with no body by default."""

    rules = GlobalRules()
    rules.hosts["example.com"] = HostRules()

    assert rules.gather_response("example.com") == ExpectedResponse()
    assert rules.gather_response("example.org") == ExpectedResponse()


def test_gather_response_gives_global_response() -> None:
    """Test that `gather_response` gives the global default response."""

    rules = GlobalRules(response=ExpectedResponse(content=b"global"))
    rules.hosts["example.com"] = HostRules()

    assert rules.gather_response("example.com") == ExpectedResponse(content=b"global")
    assert rules.gather_response("example.org") == ExpectedResponse(content=b"global")


def test_gather_response_prefers_host_response() -> None:
    """Test that `gather_response` gives precedence to a host's default response."""

    rules = GlobalRules(response=ExpectedResponse(content=b"global"))
    rules.hosts["Example.com"] = HostRules(response=ExpectedResponse(content=b"host"))

    assert rules.gather_response("example.com") == ExpectedResponse(content=b"host")
    assert rules.gather_response("example.org") == ExpectedResponse(content=b"global")


def test_gather_response_prefers_host_response_with_no_body() -> None:
    """Test that a host's default response with no body beats the global one."""

    rules = GlobalRules(response=ExpectedResponse(content=b"global"))
    rules.hosts["example.com"] = HostRules(response=ExpectedResponse())

    assert rules.gather_response("example.com") == ExpectedResponse()
