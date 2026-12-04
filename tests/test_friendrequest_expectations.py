from typing import Any
from unittest.mock import patch

import requests
from pytest import mark, raises

from friendrequest import FriendRequest, MissedCalls, UnexpectedRequest
from friendrequest.exceptions import AmbiguousHost


def test_basic_auth_header_is_seen() -> None:
    """Test that HTTP Basic authentication meets an expected header."""

    fr = FriendRequest()

    fr.expect.header("Authorization", "Basic dTpw")
    fr.expect.host("example.com").call("GET", "/profile")

    response = fr.get("https://example.com/profile", auth=("u", "p"))

    assert response.status_code == 200


def test_call() -> None:
    """Test that an expected call gets a 200 response with no body."""

    fr = FriendRequest()

    fr.expect.host("example.com").call("get", "/profile")

    response = fr.get("https://example.com/profile")

    assert response.status_code == 200
    assert response.content == b""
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


@mark.parametrize(
    "exception",
    [
        requests.ConnectionError("Connection refused"),
        requests.ConnectTimeout("Connection timed out"),
        requests.ReadTimeout("Read timed out"),
        requests.exceptions.SSLError("Certificate verify failed"),
        ValueError("foo"),
    ],
)
def test_call_with_exception(exception: Exception) -> None:
    """Test that an expected call raises the exception it's described with."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a").with_exception(exception)

    with raises(type(exception)) as ex:
        fr.get("https://example.com/a")

    assert ex.value is exception


def test_call_with_exception_can_be_caught_by_code_under_test() -> None:
    """Test that code that catches `requests` exceptions catches a described one."""

    fr = FriendRequest()
    exception = fr.ReadTimeout("Read timed out")

    fr.expect.host("example.com").get("/a").with_exception(exception)

    with patch(f"{__name__}.requests", fr):
        try:
            requests.get("https://example.com/a", timeout=3)

        except requests.RequestException as ex:
            caught: Exception | None = ex

        else:
            caught = None

    assert caught is exception


def test_call_with_exception_class() -> None:
    """Test that a call described with an exception class raises one of them."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a").with_exception(requests.ConnectTimeout)

    with raises(requests.ConnectTimeout) as ex:
        fr.get("https://example.com/a")

    assert (type(ex.value), ex.value.args) == (requests.ConnectTimeout, ())


@mark.parametrize("default", ["global", "host"])
def test_call_with_exception_ignores_default_response(default: str) -> None:
    """Test that a call described with an exception doesn't get a default response."""

    fr = FriendRequest()
    host = fr.expect.host("example.com")
    exception = requests.ConnectionError("Connection refused")

    if default == "global":
        fr.expect.default_response(json={"default": True})

    else:
        host.default_response(json={"default": True})

    host.get("/a").with_exception(exception)

    with raises(requests.ConnectionError) as ex:
        fr.get("https://example.com/a")

    assert ex.value is exception


def test_call_with_exception_is_raised_unchanged() -> None:
    """Test that a described exception is raised with nothing attached or rewritten."""

    fr = FriendRequest()
    exception = requests.ReadTimeout("Read timed out")
    before = (exception.args, dict(vars(exception)))

    fr.expect.host("example.com").get("/a").with_exception(exception)

    with raises(requests.ReadTimeout) as ex:
        fr.get("https://example.com/a")

    assert (ex.value.args, vars(ex.value)) == before


def test_call_with_exception_is_used_up() -> None:
    """Test that a call that raises is used up, so a retry is the next call."""

    fr = FriendRequest()
    host = fr.expect.host("example.com")

    host.get("/a").with_exception(requests.ConnectionError("Connection reset"))
    host.get("/a").with_response(json={"a": 1})

    with raises(requests.ConnectionError):
        fr.get("https://example.com/a")

    response = fr.get("https://example.com/a")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com/a")

    assert response.json() == {"a": 1}
    assert ex.value.problem == "no more calls expected"


@mark.parametrize(
    ("url", "headers", "problem"),
    [
        (
            "https://example.com/b",
            {"Authorization": "my-api-key"},
            "expected GET https://example.com/a next",
        ),
        (
            "https://example.com/a",
            {},
            "expected header 'Authorization' but saw none",
        ),
    ],
)
def test_call_with_exception_must_still_be_expected(
    url: str,
    headers: dict[str, str],
    problem: str,
) -> None:
    """Test that an unexpected request doesn't raise or use up a described exception."""

    fr = FriendRequest()
    exception = requests.ConnectionError("Connection refused")

    fr.expect.header("Authorization", "my-api-key")
    fr.expect.host("example.com").get("/a").with_exception(exception)

    with raises(UnexpectedRequest) as unexpected:
        fr.get(url, headers=headers)

    with raises(requests.ConnectionError) as expected:
        fr.get("https://example.com/a", headers={"Authorization": "my-api-key"})

    assert unexpected.value.problem == problem
    assert expected.value is exception


def test_call_with_exception_then_response_responds() -> None:
    """Test that a response described after an exception is what the call gets."""

    fr = FriendRequest()
    call = fr.expect.host("example.com").get("/a")

    call.with_exception(requests.ConnectionError("Connection refused"))
    call.with_response(json={"a": 1})

    assert fr.get("https://example.com/a").json() == {"a": 1}


@mark.parametrize(
    ("url", "params"),
    [
        (
            "https://example.com/users",
            {"page": 2, "tag": ["a", "b"]},
        ),
        (
            "https://example.com/users",
            {"tag": ["a", "b"], "page": "2"},
        ),
        (
            "https://example.com/users?tag=a&tag=b&page=2",
            None,
        ),
        (
            "https://example.com/users?tag=a",
            {"page": 2, "tag": "b"},
        ),
    ],
)
def test_call_with_params(url: str, params: dict[str, Any] | None) -> None:
    """Test that a call's expected query parameters are met however they're sent."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/users", params={"page": 2, "tag": ["a", "b"]})

    assert fr.get(url, params=params).status_code == 200


def test_call_with_response() -> None:
    """Test that an expected call gets the response it's described with."""

    fr = FriendRequest()

    fr.expect.host("api.bunny.net").get("/dnszone/123").with_response(
        status=200,
        json={"foo": "bar"},
    )

    response = fr.get("https://api.bunny.net/dnszone/123")

    assert response.status_code == 200
    assert response.json() == {"foo": "bar"}
    assert response.headers["Content-Type"] == "application/json"


def test_call_with_plain_text_response() -> None:
    """Test that an expected call gets the plain text body it's described with."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a").with_response(body="hello, wörld")

    response = fr.get("https://example.com/a")

    assert response.text == "hello, wörld"
    assert response.content == "hello, wörld".encode()
    assert response.headers["Content-Type"] == "text/plain; charset=utf-8"


def test_call_with_response_without_arguments() -> None:
    """Test that `with_response` with no arguments gives an empty 200 response."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a")
    fr.expect.host("example.com").get("/b").with_response()

    a = fr.get("https://example.com/a")
    b = fr.get("https://example.com/b")

    assert (a.status_code, a.content, a.headers) == (200, b"", b.headers)
    assert (b.status_code, b.content) == (200, b"")


def test_call_with_stream() -> None:
    """Test that a streamed call's response is left unread."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a").with_response(json={"a": 1})

    response = fr.get("https://example.com/a", stream=True)

    assert response.raw.read() == b'{"a": 1}'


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


def test_call_with_unmet_params() -> None:
    """Test that an expected call must carry exactly its expected query parameters."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/users", params={"page": 2})

    with raises(UnexpectedRequest) as ex:
        fr.get(
            "https://example.com/users",
            params={"page": 3, "debug": "1"},
        )

    expect = (
        "Unexpected GET https://example.com/users?page=3&debug=1: "
        "expected query parameter 'page' value '2' but saw '3'; "
        "unexpected query parameter 'debug'"
    )

    assert str(ex.value) == expect


def test_call_without_host() -> None:
    """Test that a call expected without a host is expected of the only host."""

    fr = FriendRequest()

    fr.expect.host("api.bunny.net")
    fr.expect.get("/dnszone/123").with_response(json={"foo": "bar"})

    response = fr.get("https://api.bunny.net/dnszone/123")

    assert response.status_code == 200
    assert response.json() == {"foo": "bar"}


def test_call_without_host_must_carry_host_header() -> None:
    """Test that a call expected without a host must carry its host's headers."""

    fr = FriendRequest()

    fr.expect.host("example.com").header("Authorization", "my-api-key")
    fr.expect.get("/profile")

    with raises(UnexpectedRequest) as ex:
        fr.get("https://example.com/profile")

    assert ex.value.problem == "expected header 'Authorization' but saw none"

    response = fr.get(
        "https://example.com/profile",
        headers={"Authorization": "my-api-key"},
    )

    assert response.status_code == 200


def test_calls_get_their_own_responses() -> None:
    """Test that each expected call gets its own response, in order."""

    fr = FriendRequest()

    host = fr.expect.host("example.com")
    host.post("/token").with_response(status=201, json={"token": "abc"})
    host.get("/profile").with_response(status=404, json={"error": "gone"})
    host.delete("/token")

    token = fr.post("https://example.com/token")
    profile = fr.get("https://example.com/profile")
    deleted = fr.delete("https://example.com/token")

    assert (token.status_code, token.json()) == (201, {"token": "abc"})
    assert (profile.status_code, profile.json()) == (404, {"error": "gone"})
    assert (deleted.status_code, deleted.content) == (200, b"")

    with raises(fr.HTTPError):
        profile.raise_for_status()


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


def test_host_after_call_without_host_is_made() -> None:
    """Test that no other host can be added even after the call without one is made."""

    fr = FriendRequest()

    fr.expect.host("example.com")
    fr.expect.get("/a")

    assert fr.get("https://example.com/a").status_code == 200

    with raises(AmbiguousHost) as ex:
        fr.expect.host("example.org")

    expect = (
        "can't expect host 'example.org' because a call without a host made "
        "'example.com' the only host"
    )

    assert str(ex.value) == expect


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


def test_unexpected_request_does_not_use_up_response() -> None:
    """Test that a failed request leaves the expected call's response to be given."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a").with_response(json={"a": 1})

    with raises(UnexpectedRequest):
        fr.get("https://example.com/b")

    assert fr.get("https://example.com/a").json() == {"a": 1}


def test_default_response() -> None:
    """Test that a call without a `with_response` gets the default response."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/a")
    fr.expect.default_response(json={})

    response = fr.get("https://example.com/a")

    assert response.status_code == 200
    assert response.json() == {}
    assert response.headers["Content-Type"] == "application/json"


def test_default_response_of_host_overrides_global() -> None:
    """Test that a host's default response is preferred, for that host only."""

    fr = FriendRequest()

    fr.expect.default_response(json={"from": "global"})
    fr.expect.host("example.com").default_response(json={"from": "host"})
    fr.expect.host("example.net").default_response()

    fr.expect.host("example.com").get("/a")
    fr.expect.host("example.org").get("/a")
    fr.expect.host("example.net").get("/a")

    assert fr.get("https://EXAMPLE.com/a").json() == {"from": "host"}
    assert fr.get("https://example.org/a").json() == {"from": "global"}

    empty = fr.get("https://example.net/a")

    assert empty.content == b""
    assert not empty.headers


@mark.parametrize("default", ["global", "host", "both"])
def test_default_response_is_not_given_to_described_calls(default: str) -> None:
    """Test that a call that describes its own response gets no default response."""

    fr = FriendRequest()
    host = fr.expect.host("example.com")

    if default != "host":
        fr.expect.default_response(json={"from": "global"})

    if default != "global":
        host.default_response(json={"from": "host"})

    host.get("/a").with_response()
    host.get("/b").with_response(status=404)
    host.get("/c").with_response(status=204)
    host.get("/d").with_response(body="foo")

    a = fr.get("https://example.com/a")
    b = fr.get("https://example.com/b")
    c = fr.get("https://example.com/c")
    d = fr.get("https://example.com/d")

    assert (a.status_code, a.content, len(a.headers)) == (200, b"", 0)
    assert (b.status_code, b.content, len(b.headers)) == (404, b"", 0)
    assert (c.status_code, c.content, len(c.headers)) == (204, b"", 0)
    assert (d.status_code, d.content) == (200, b"foo")

    with raises(requests.JSONDecodeError) as ex:
        a.json()

    expect = (
        "friendrequest: there's no JSON to decode because the response to GET "
        "https://example.com/a has no body. Give it one with "
        "`.with_response(json=...)`."
    )

    assert ex.value.__notes__ == [expect]


def test_default_response_to_head_has_no_body() -> None:
    """Test that a HEAD request gets the default response without its body."""

    fr = FriendRequest()

    fr.expect.host("example.com").head("/a")
    fr.expect.default_response(json={})

    response = fr.head("https://example.com/a")

    assert response.content == b""
    assert response.headers["Content-Type"] == "application/json"


def test_head_with_response_has_no_body() -> None:
    """Test that a HEAD request gets its described response without its body."""

    fr = FriendRequest()

    fr.expect.host("example.com").head("/a").with_response(json={"foo": "bar"})

    response = fr.head("https://example.com/a")

    assert response.content == b""
    assert response.headers["Content-Type"] == "application/json"


def test_json_of_undescribed_response_explains_itself() -> None:
    """Test that decoding a response that was never described explains the fix."""

    fr = FriendRequest()

    fr.expect.host("example.com").get("/users/me")

    response = fr.get("https://example.com/users/me")

    with raises(requests.JSONDecodeError) as ex:
        response.json()

    assert str(ex.value) == "Expecting value: line 1 column 1 (char 0)"

    expect = (
        "friendrequest: there's no JSON to decode because the response to GET "
        "https://example.com/users/me has no body. Give this call one with "
        "`.with_response(json=...)`, or set a default for every call with "
        "`default_response(json=...)`."
    )

    assert ex.value.__notes__ == [expect]


@mark.parametrize(
    "status",
    [
        100,
        204,
        205,
        304,
    ],
)
def test_status_without_body_is_rejected_when_described(status: int) -> None:
    """Test that a body for a status with none fails the test, not the request."""

    fr = FriendRequest()
    call = fr.expect.host("example.com").get("/a")

    with raises(ValueError):
        call.with_response(json={}, status=status)

    call.with_response(status=status)

    response = fr.get("https://example.com/a")

    assert (response.status_code, response.content) == (status, b"")


@mark.parametrize(
    "kwargs",
    [
        {"json": {"Name": "example", "Tags": ["a"]}},
        {"json": {"Tags": ["a"], "Name": "example"}},
        {"data": '{"Name":"example","Tags":["a"]}'},
        {"data": b'{\n  "Tags": ["a"],\n  "Name": "example"\n}'},
    ],
)
def test_call_with_json_body(kwargs: dict[str, Any]) -> None:
    """Test that a call's expected JSON body is met however it's sent."""

    fr = FriendRequest()

    fr.expect.host("example.com")

    fr.expect.post(
        "/storagezone",
        json={"Name": "example", "Tags": ["a"]},
    ).with_response(
        json={"Id": 1},
    )

    response = fr.post("https://example.com/storagezone", **kwargs)

    actual = response.json()
    expect = {"Id": 1}

    assert actual == expect


@mark.parametrize(
    ("kwargs", "expect"),
    [
        (
            {"json": 2},
            "expected JSON body 1 but saw 2",
        ),
        (
            {},
            "expected JSON body 1 but saw no body",
        ),
        (
            {"data": "a=1"},
            "expected JSON body 1 but saw 'a=1', which isn't JSON",
        ),
    ],
)
def test_call_with_unmet_json_body(kwargs: dict[str, Any], expect: str) -> None:
    """Test that a request without the expected JSON body is unexpected."""

    fr = FriendRequest()

    fr.expect.host("example.com").post("/a", json=1)

    with raises(UnexpectedRequest) as ex:
        fr.post("https://example.com/a", **kwargs)

    assert ex.value.problem == expect


def test_call_with_unmet_body_is_not_used_up() -> None:
    """Test that a request with the wrong body leaves the call expected."""

    fr = FriendRequest()

    fr.expect.host("example.com").put("/a", body="foo")

    with raises(UnexpectedRequest):
        fr.put("https://example.com/a", data="bar")

    with raises(MissedCalls):
        fr.assert_all_called()

    fr.put("https://example.com/a", data="foo")

    fr.assert_all_called()


def test_call_with_plain_text_body() -> None:
    """Test that a call's expected plain text body is compared exactly."""

    fr = FriendRequest()
    host = fr.expect.host("example.com")

    host.post("/a", body="hello, wörld")
    host.post("/a", body="hello, wörld")

    data = "hello, wörld".encode()
    fr.post("https://example.com/a", data=data)

    with raises(UnexpectedRequest) as ex:
        fr.post("https://example.com/a", data="hello, world")

    expect = "expected body 'hello, wörld' but saw 'hello, world'"

    assert ex.value.problem == expect


def test_call_with_no_body() -> None:
    """Test that a call expected with an empty body rejects a request with one."""

    fr = FriendRequest()

    fr.expect.host("example.com").delete("/a", body="")

    with raises(UnexpectedRequest) as ex:
        fr.delete("https://example.com/a", json={"force": True})

    fr.delete("https://example.com/a")

    expect = "expected no body but saw '{\"force\": true}'"

    assert ex.value.problem == expect


@mark.parametrize(
    "kwargs",
    [
        {},
        {"data": "foo"},
        {"json": {"a": 1}},
    ],
)
def test_call_without_body_accepts_any_body(kwargs: dict[str, Any]) -> None:
    """Test that a call that doesn't describe a body accepts any body."""

    fr = FriendRequest()

    fr.expect.host("example.com").post("/a")

    response = fr.post("https://example.com/a", **kwargs)

    assert response.status_code == 200
