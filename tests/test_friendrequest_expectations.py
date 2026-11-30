from unittest.mock import patch

import requests
from pytest import raises

from friendrequest import FriendRequest, UnexpectedRequest


def test_basic_auth_header_is_seen() -> None:
    """Test that HTTP Basic authentication meets an expected header."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "Basic dTpw")
    fr.expect.host("example.com").call("GET", "/profile")

    response = fr.get("https://example.com/profile", auth=("u", "p"))

    assert response.status_code == 200


def test_call() -> None:
    """Test that an expected call gets an empty 200 response."""

    fr = FriendRequest()

    fr.expect.host("example.com").call("get", "/profile")

    response = fr.get("https://example.com/profile")

    assert response.status_code == 200
    assert response.url == "https://example.com/profile"
    assert response.request.method == "GET"


def test_call_made_twice() -> None:
    """Test that an expected call can't be made more times than it's expected."""

    fr = FriendRequest()

    fr.expect.host("example.com").call("GET", "/profile")

    fr.get("https://example.com/profile")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com/profile")

    expect = "Unexpected GET https://example.com/profile: no more calls expected"

    assert str(ex.value) == expect


def test_call_to_other_host() -> None:
    """Test that a call expected of one host isn't expected of another."""

    fr = FriendRequest()

    fr.expect.host("example.com").call("GET", "/profile")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.org/profile")

    assert ex.value.problem == "expected GET https://example.com/profile next"


def test_call_with_unmet_header() -> None:
    """Test that an expected call must still carry the expected headers."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")
    fr.expect.host("example.com").call("GET", "/profile")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com/profile")

    assert ex.value.problem == "expected header 'Authorization' but saw none"

    # The failed request didn't use up the expected call.
    response = fr.get(
        "https://example.com/profile",
        headers={"Authorization": "my-api-key"},
    )

    assert response.status_code == 200


def test_calls_in_order() -> None:
    """Test that expected calls can be made in the order that they're expected."""

    fr = FriendRequest()

    host = fr.expect.host("example.com")
    host.call("GET", "/a")
    host.call("GET", "/b")
    host.call("GET", "/a")

    assert fr.get("https://example.com/a").url == "https://example.com/a"
    assert fr.get("https://example.com/b").url == "https://example.com/b"
    assert fr.get("https://example.com/a").url == "https://example.com/a"


def test_calls_in_order_across_hosts_and_methods() -> None:
    """Test that expected calls are ordered across every host and method."""

    fr = FriendRequest()

    fr.expect.host("example.com").call("POST", "/token")
    fr.expect.host("example.org").call("GET", "/profile")
    fr.expect.host("example.com").call("DELETE", "/token")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.org/profile")

    assert ex.value.problem == "expected POST https://example.com/token next"

    assert fr.post("https://example.com/token").status_code == 200
    assert fr.get("https://example.org/profile").status_code == 200
    assert fr.delete("https://example.com/token").status_code == 200


def test_calls_out_of_order() -> None:
    """Test that expected calls can't be made out of order."""

    fr = FriendRequest()

    host = fr.expect.host("example.com")
    host.call("GET", "/a")
    host.call("GET", "/b")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com/b")

    assert ex.value.problem == "expected GET https://example.com/a next"

    # The failed request didn't use up either expected call.
    assert fr.get("https://example.com/a").status_code == 200
    assert fr.get("https://example.com/b").status_code == 200


def test_global_and_host_headers() -> None:
    """Test that a request must carry both the global and host-specific headers."""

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
    """Test that a request must carry a global header."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com", headers={"Accept": "application/json"})

    assert ex.value.problem == "expected header 'Authorization' but saw 'Accept'"


def test_headers_alone_do_not_expect_a_request() -> None:
    """Test that meeting the expected headers doesn't make a request expected."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com", headers={"Authorization": "my-api-key"})

    assert ex.value.problem == "no more calls expected"


def test_host_header_met() -> None:
    """Test that a request that carries its host's header is expected."""

    fr = FriendRequest()

    host = fr.expect.host("example.com")
    host.header("Authorization", "my-api-key")
    host.call("GET", "/profile")

    response = fr.get(
        "https://EXAMPLE.com/profile",
        headers={"authorization": "my-api-key"},
    )

    assert response.status_code == 200


def test_host_header_not_expected_of_other_hosts() -> None:
    """Test that a host-specific header isn't expected of requests to other hosts."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")
    fr.expect.host("example.org").call("GET", "/profile")

    assert fr.get("https://example.org/profile").status_code == 200


def test_host_header_overrides_global_header() -> None:
    """Test that a host-specific header value replaces the global value for a host."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "my-api-key")
    fr.expect.host("example.com").header("Authorization", "my-example-key")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com", headers={"Authorization": "my-api-key"})

    expect = (
        "expected header 'Authorization' value 'my-example-key' but saw 'my-api-key'"
    )

    assert ex.value.problem == expect


def test_patched_over_requests() -> None:
    """Test that expectations are held when patched over a module's `requests`."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")
    fr.expect.host("example.com").call("GET", "/profile")

    with patch(f"{__name__}.requests", fr):
        with raises(UnexpectedRequest) as ex:
            requests.get("https://example.com/profile")

        response = requests.get(
            "https://example.com/profile",
            headers={"Authorization": "my-api-key"},
        )

    assert ex.value.problem == "expected header 'Authorization' but saw none"
    assert response.status_code == 200
