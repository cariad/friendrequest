from pytest import mark, raises

from friendrequest.call import Call
from friendrequest.exceptions import AmbiguousHost
from friendrequest.expectations import GlobalExpectations
from friendrequest.expected_response import ExpectedResponse
from friendrequest.rules import GlobalRules


def test_call_rejects_no_hosts() -> None:
    """Test that a call can't be expected without a host before any host is."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    with raises(AmbiguousHost) as ex:
        expectations.get("/a")

    expect = "can't expect a call without a host because no hosts are expected"

    assert str(ex.value) == expect
    assert rules.calls == []
    assert rules.hosts == {}
    assert rules.hosts_locked is False


def test_call_rejects_several_hosts() -> None:
    """Test that a call can't be expected without a host when several hosts are."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com")
    expectations.host("example.org").header("Authorization", "my-api-key")

    with raises(AmbiguousHost) as ex:
        expectations.get("/a")

    expect = (
        "can't expect a call without a host because several hosts are expected: "
        "'example.com', 'example.org'"
    )

    assert str(ex.value) == expect
    assert rules.calls == []
    assert list(rules.hosts) == ["example.com", "example.org"]
    assert rules.hosts_locked is False


def test_call_rejected_for_its_path_does_not_stop_other_hosts() -> None:
    """Test that a rejected call without a host leaves other hosts free to be added."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com")

    with raises(ValueError) as ex:
        expectations.get("a")

    assert str(ex.value) == "expected path 'a' to start with '/'"

    expectations.host("example.org")

    assert rules.calls == []
    assert list(rules.hosts) == ["example.com", "example.org"]


def test_call_records_calls_in_order_with_host_calls() -> None:
    """Test that calls are recorded in order whether or not they name their host."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    host = expectations.host("example.com")
    host.get("/a")
    expectations.get("/b")
    host.get("/c")
    host.header("Accept", "text/plain")
    expectations.get("/d")

    expect = [
        Call("GET", "https://example.com/a"),
        Call("GET", "https://example.com/b"),
        Call("GET", "https://example.com/c"),
        Call("GET", "https://example.com/d"),
    ]

    assert rules.calls == expect
    assert rules.hosts["example.com"].headers == {"Accept": "text/plain"}


def test_host_rejects_another_host_after_call() -> None:
    """Test that another host can't be added after a call without a host."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com")
    expectations.get("/a")

    with raises(AmbiguousHost) as ex:
        expectations.host("example.org")

    expect = (
        "can't expect host 'example.org' because a call without a host made "
        "'example.com' the only host"
    )

    assert str(ex.value) == expect
    assert list(rules.hosts) == ["example.com"]
    assert rules.calls == [Call("GET", "https://example.com/a")]


@mark.parametrize(
    ("first", "again"),
    [
        ("example.com", "example.com"),
        ("example.com", "EXAMPLE.COM"),
        ("EXAMPLE.com", "example.com"),
    ],
)
def test_host_gets_the_only_host_after_call(first: str, again: str) -> None:
    """Test that the only host can still be got after a call without a host."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host(first)
    expectations.get("/a")
    expectations.host(again).get("/b")
    expectations.get("/c")

    expect = [
        Call("GET", "https://example.com/a"),
        Call("GET", "https://example.com/b"),
        Call("GET", "https://example.com/c"),
    ]

    assert rules.calls == expect
    assert list(rules.hosts) == [first]


@mark.parametrize(
    "name",
    [
        "example.com/profile",
        "https://example.com",
        "https://example.org",
    ],
)
def test_host_rejects_invalid_name_after_call(name: str) -> None:
    """Test that a name that isn't a host name is rejected as one, not as a host."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.host("example.com")
    expectations.get("/a")

    with raises(ValueError) as ex:
        expectations.host(name)

    assert str(ex.value) == f"expected {name!r} to be only a host name"
    assert list(rules.hosts) == ["example.com"]


def test_default_response_records_json() -> None:
    """Test that a default JSON response is recorded in these rules only."""

    rules = GlobalRules()

    GlobalExpectations(rules).default_response(json={})

    actual = rules.response

    expect = ExpectedResponse(
        content=b"{}",
        content_type="application/json",
    )

    assert actual == expect
    assert rules.hosts == {}


def test_default_response_records_body() -> None:
    """Test that a default plain text response is recorded."""

    rules = GlobalRules()

    GlobalExpectations(rules).default_response(body="foo")

    actual = rules.response

    expect = ExpectedResponse(
        content=b"foo",
        content_type="text/plain; charset=utf-8",
    )

    assert actual == expect


def test_default_response_without_arguments_records_no_body() -> None:
    """Test that a default response described again with nothing has no body."""

    rules = GlobalRules()
    expectations = GlobalExpectations(rules)

    expectations.default_response(json={})
    expectations.default_response()

    assert rules.response == ExpectedResponse()


def test_default_response_rejects_body_and_json() -> None:
    """Test that a default response can't describe both kinds of body."""

    rules = GlobalRules()

    with raises(ValueError) as ex:
        GlobalExpectations(rules).default_response(body="foo", json={})

    assert str(ex.value) == "default_response can't describe both `body` and `json`"
    assert rules.response is None


def test_default_response_does_not_accept_status() -> None:
    """Test that a default response can't describe a status."""

    rules = GlobalRules()

    with raises(TypeError):
        GlobalExpectations(rules).default_response(status=404)  # type: ignore[call-arg]
