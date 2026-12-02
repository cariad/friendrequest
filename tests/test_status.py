from pytest import mark

from friendrequest.status import status_allows_body


@mark.parametrize(
    ("status", "expect"),
    [
        (99, True),
        (100, False),
        (103, False),
        (199, False),
        (200, True),
        (203, True),
        (204, False),
        (205, False),
        (303, True),
        (304, False),
        (305, True),
        (404, True),
        (500, True),
    ],
)
def test_status_allows_body(status: int, expect: bool) -> None:
    """Test that only statuses without a body are disallowed."""

    assert status_allows_body(status) is expect
