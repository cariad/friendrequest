from unittest.mock import patch

import requests
from pytest import raises

from friendrequest import FriendRequest, UnexpectedRequest


def test_global_and_host_headers() -> None:
    """Test a request must carry both the global and host-specific headers."""

    fr = FriendRequest()

    fr.expect.header("User-Agent", "my-app")
    fr.expect.host("example.com").header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com")

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'User-Agent' but saw none; "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect


def test_global_header() -> None:
    """Test a global header is missed."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com", headers={"Accept": "application/json"})

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw 'Accept'"
    )

    assert str(ex.value) == expect


def test_global_header_with_wrong_value() -> None:
    """Test a global header with the wrong value is reported."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.post(
            "https://example.com",
            headers={"Authorization": "old-api-key"},
            json={"name": "Cariad"},
        )

    expect = (
        "Unexpected POST https://example.com/: "
        "expected header 'Authorization' value 'my-api-key' but saw 'old-api-key'"
    )

    assert str(ex.value) == expect


def test_host_header() -> None:
    """Test a host-specific header is missed."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com")

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect


def test_host_header_met() -> None:
    """Test a request that carries its host's header passes the header check."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get(
            "https://EXAMPLE.com:8443/profile",
            headers={"authorization": "my-api-key"},
        )

    # Requests can't be expected individually yet, so this is as far as a request
    # that meets its header expectations can get.
    expect = "Unexpected GET https://example.com:8443/profile: no matching expectation"

    assert str(ex.value) == expect


def test_host_header_not_expected_of_other_hosts() -> None:
    """Test a host-specific header isn't expected of requests to other hosts."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.org")

    expect = "Unexpected GET https://example.org/: no matching expectation"

    assert str(ex.value) == expect


def test_host_header_overrides_global_header() -> None:
    """Test a host-specific header value replaces the global value for that host."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")
    fr.expect.host("example.com").header("Authorization", "my-example-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com", headers={"Authorization": "my-api-key"})

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' value 'my-example-key' but saw 'my-api-key'"
    )

    assert str(ex.value) == expect


def test_patched_over_requests() -> None:
    """Test expectations are held when patched over a module's `requests`."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")

    with (
        patch(f"{__name__}.requests", fr),
        raises(UnexpectedRequest) as ex,
    ):
        requests.get(
            "https://example.com/profile",
            headers={"Accept": "application/json"},
        )

    expect = (
        "Unexpected GET https://example.com/profile: "
        "expected header 'Authorization' but saw 'Accept'"
    )

    assert str(ex.value) == expect
