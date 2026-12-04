from pytest import mark

from friendrequest.queries import get_header_problems
from tests.request_helpers import make_request


def test_bytes_header_name() -> None:
    """Test that a request's bytes header name matches a string one."""

    request = make_request(headers={b"Authorization": "my-api-key"})

    assert get_header_problems(request, {"Authorization": "my-api-key"}) == []


def test_bytes_header_value() -> None:
    """Test that a request's bytes header value is normalised before it's compared."""

    request = make_request(headers={"Authorization": b"caf\xe9"})

    assert get_header_problems(request, {"Authorization": "café"}) == []


def test_every_problem_is_reported() -> None:
    """Test that every header problem is reported, in expectation order."""

    request = make_request(
        headers={
            "Accept": "text/html",
            "User-Agent": "friendrequest",
        },
    )

    headers = {
        "Authorization": "my-api-key",
        "Accept": "application/json",
        "User-Agent": "friendrequest",
    }

    expect = [
        "expected header 'Authorization' but saw 'Accept', 'User-Agent'",
        "expected header 'Accept' value 'application/json' but saw 'text/html'",
    ]

    assert get_header_problems(request, headers) == expect


@mark.parametrize(
    "name",
    [
        "Authorization",
        "authorization",
    ],
)
def test_expected_header(name: str) -> None:
    """Test that an expected header has no problems, whatever the name's case."""

    request = make_request(headers={name: "my-api-key"})

    assert get_header_problems(request, {"Authorization": "my-api-key"}) == []


def test_extra_headers() -> None:
    """Test that headers that weren't expected aren't a problem."""

    request = make_request(
        headers={
            "Accept": "application/json",
            "Authorization": "my-api-key",
        },
    )

    assert get_header_problems(request, {"Authorization": "my-api-key"}) == []


def test_last_colliding_header_name_wins() -> None:
    """Test that the last of several colliding header names provides the value."""

    request = make_request(
        headers={
            "Authorization": "first",
            "authorization": "second",
            b"Authorization": "last",
        },
    )

    assert get_header_problems(request, {"Authorization": "last"}) == []


@mark.parametrize(
    ("actual", "saw"),
    [
        ({}, "none"),
        ({"Accept": "application/json"}, "'Accept'"),
        ({"accept": "application/json"}, "'accept'"),
    ],
)
def test_missing_header(actual: dict[str, str], saw: str) -> None:
    """Test that a missing expected header is a problem that names what was seen."""

    request = make_request(headers=actual)

    expect = [f"expected header 'Authorization' but saw {saw}"]

    assert get_header_problems(request, {"Authorization": "my-api-key"}) == expect


def test_multiple_expected_headers() -> None:
    """Test that a request with every expected header has no problems."""

    headers = {
        "Accept": "application/json",
        "Authorization": "my-api-key",
    }

    assert get_header_problems(make_request(headers=headers), headers) == []


@mark.parametrize(
    "actual",
    [
        {},
        {"Accept": "application/json"},
    ],
)
def test_no_expected_headers(actual: dict[str, str]) -> None:
    """Test that any request's headers are fine when none are expected."""

    assert get_header_problems(make_request(headers=actual), {}) == []


@mark.parametrize(
    ("actual", "value", "saw"),
    [
        ("their-api-key", "my-api-key", "'their-api-key'"),
        # Header values are compared case-sensitively.
        ("My-Api-Key", "my-api-key", "'My-Api-Key'"),
        # The problem should show bytes decoded ('café'), not as b'caf\xe9'.
        (b"caf\xe9", "cafe", "'café'"),
    ],
)
def test_wrong_header_value(actual: str | bytes, value: str, saw: str) -> None:
    """Test that the wrong value for an expected header is a problem."""

    request = make_request(headers={"Authorization": actual})

    expect = [f"expected header 'Authorization' value {value!r} but saw {saw}"]

    assert get_header_problems(request, {"Authorization": value}) == expect
