from pytest import mark, raises
from requests.structures import CaseInsensitiveDict

from friendrequest import UnexpectedRequest
from friendrequest.queries import assert_headers_are_expected
from tests.request_helpers import make_request


def test_bytes_header_name_passes() -> None:
    """Test that a bytes header name matches a string one."""

    req = make_request({b"Authorization": "my-api-key"})
    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    assert_headers_are_expected(
        req,
        expect_headers,
    )


@mark.parametrize(
    ("actual", "expected"),
    [
        (b"my-api-key", "my-api-key"),
        ("my-api-key", b"my-api-key"),
        # 0xE9 is "é" in Latin-1 but isn't valid UTF-8, so these only pass if
        # bytes are decoded as Latin-1.
        (b"caf\xe9", "café"),
        ("café", b"caf\xe9"),
    ],
)
def test_bytes_header_value_passes(
    actual: str | bytes,
    expected: str | bytes,
) -> None:
    """Test that a bytes header value matches its Latin-1 decoded string."""

    req = make_request({"Authorization": actual})
    expect_headers = CaseInsensitiveDict({"Authorization": expected})

    assert_headers_are_expected(
        req,
        expect_headers,
    )


def test_every_problem_is_reported() -> None:
    """Test that every header problem is reported together, in expectation order."""

    req = make_request(
        {
            "Accept": "text/html",
            "User-Agent": "friendrequest",
        },
    )

    expect_headers = CaseInsensitiveDict(
        {
            "Authorization": "my-api-key",
            "Accept": "application/json",
            "User-Agent": "friendrequest",
        },
    )

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw 'Accept', 'User-Agent'; "
        "expected header 'Accept' value 'application/json' but saw 'text/html'"
    )

    assert str(ex.value) == expect


@mark.parametrize(
    "name",
    [
        "Authorization",
        "authorization",
    ],
)
def test_expected_header_passes(name: str) -> None:
    """Test that a request with an expected header passes, whatever the name's case."""

    req = make_request({name: "my-api-key"})
    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    assert_headers_are_expected(
        req,
        expect_headers,
    )


def test_extra_headers_pass() -> None:
    """Test that headers that weren't expected don't make a request unexpected."""

    req = make_request(
        {
            "Accept": "application/json",
            "Authorization": "my-api-key",
        },
    )

    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    assert_headers_are_expected(
        req,
        expect_headers,
    )


def test_header_value_is_case_sensitive() -> None:
    """Test that an expected header's value is compared case-sensitively."""

    req = make_request({"Content-Type": "Application/JSON"})
    expect_headers = CaseInsensitiveDict({"Content-Type": "application/json"})

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Content-Type' value 'application/json' "
        "but saw 'Application/JSON'"
    )

    assert str(ex.value) == expect


def test_last_colliding_header_name_wins() -> None:
    """Test that the last of several colliding header names provides the value."""

    req = make_request(
        {
            "Authorization": "first",
            "authorization": "second",
            b"Authorization": "last",
        },
    )

    expect_headers = CaseInsensitiveDict({"Authorization": "last"})

    assert_headers_are_expected(
        req,
        expect_headers,
    )


@mark.parametrize(
    "name",
    [
        "Accept",
        "accept",
    ],
)
def test_missing_header(name: str) -> None:
    """Test that a missing expected header is unexpected, keeping name case."""

    req = make_request({name: "application/json"})
    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        f"expected header 'Authorization' but saw '{name}'"
    )

    assert str(ex.value) == expect
    assert ex.value.request is req


def test_missing_header_without_any_headers() -> None:
    """Test that a request without any headers is unexpected."""

    req = make_request()
    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect


def test_multiple_expected_headers_pass() -> None:
    """Test that a request with every expected header passes."""

    req = make_request(
        {
            "Accept": "application/json",
            "Authorization": "my-api-key",
        },
    )

    expect_headers = CaseInsensitiveDict(
        {
            "Accept": "application/json",
            "Authorization": "my-api-key",
        },
    )

    assert_headers_are_expected(
        req,
        expect_headers,
    )


@mark.parametrize(
    "headers",
    [
        {},
        {"Accept": "application/json"},
    ],
)
def test_no_expected_headers_passes(headers: dict[str, str]) -> None:
    """Test that any request passes when no headers are expected."""

    req = make_request(headers)
    expect_headers: CaseInsensitiveDict[str] = CaseInsensitiveDict()

    assert_headers_are_expected(
        req,
        expect_headers,
    )


@mark.parametrize(
    ("actual", "expected", "expect_repr", "actual_repr"),
    [
        # The message should show bytes decoded ('café'), not as b'caf\xe9'.
        (b"caf\xe9", "cafe", "'cafe'", "'café'"),
        ("cafe", b"caf\xe9", "'café'", "'cafe'"),
    ],
)
def test_wrong_bytes_header_value(
    actual: str | bytes,
    expected: str | bytes,
    expect_repr: str,
    actual_repr: str,
) -> None:
    """Test that a mismatched bytes header value is unexpected, decoded."""

    req = make_request({"Authorization": actual})
    expect_headers = CaseInsensitiveDict({"Authorization": expected})

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        f"expected header 'Authorization' value {expect_repr} but saw {actual_repr}"
    )

    assert str(ex.value) == expect


def test_wrong_header_value() -> None:
    """Test that a request with the wrong value for an expected header is unexpected."""

    req = make_request({"Authorization": "their-api-key"})
    expect_headers = CaseInsensitiveDict({"Authorization": "my-api-key"})

    with raises(UnexpectedRequest) as ex:
        assert_headers_are_expected(
            req,
            expect_headers,
        )

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' value 'my-api-key' but saw 'their-api-key'"
    )

    assert str(ex.value) == expect
    assert ex.value.request is req
