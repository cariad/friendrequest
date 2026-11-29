from pytest import raises

from friendrequest import UnexpectedRequest
from friendrequest.global_expectations import GlobalExpectations
from tests.request_helpers import make_request


def test_assert_request_passes_without_expectations() -> None:
    """Test that any request is expected when there are no expectations."""

    request = make_request({"Accept": "text/plain"})
    GlobalExpectations().assert_request(request)


def test_assert_request_passes_with_expected_header() -> None:
    """Test that a request with an expected header is expected."""

    expectations = GlobalExpectations()
    expectations.header("Authorization", "my-api-key")

    request = make_request({"authorization": "my-api-key"})
    expectations.assert_request(request)


def test_assert_request_raises_without_expected_header() -> None:
    """Test that a request without an expected header is unexpected."""

    expectations = GlobalExpectations()
    expectations.header("Authorization", "my-api-key")

    request = make_request()

    with raises(UnexpectedRequest) as ex:
        expectations.assert_request(request)

    expect = (
        "Unexpected GET https://example.com/: "
        "expected header 'Authorization' but saw none"
    )

    assert str(ex.value) == expect
