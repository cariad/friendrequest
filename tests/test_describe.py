from pytest import raises

from friendrequest.describe import describe_response
from friendrequest.expected_response import ExpectedResponse


def test_describe_response_defaults() -> None:
    """Test that a response described with nothing is a 200 with no body."""

    assert describe_response("foo") == ExpectedResponse()


def test_describe_response_names_describer_in_errors() -> None:
    """Test that errors name the function the response was described with."""

    with raises(ValueError) as both:
        describe_response("foo", body="bar", json={})

    with raises(TypeError) as not_str:
        describe_response("foo", body=1)  # type: ignore[arg-type]

    with raises(ValueError) as no_body:
        describe_response("foo", json={}, status=204)

    expect_no_body = "foo can't describe a body because a 204 response has none"

    assert str(both.value) == "foo can't describe both `body` and `json`"
    assert str(not_str.value) == "foo `body` must be a str, not int"
    assert str(no_body.value) == expect_no_body
