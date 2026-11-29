from pytest import mark, raises

from friendrequest.headers import header_name


@mark.parametrize(
    ("name", "expect"),
    [
        ("Authorization", "Authorization"),
        ("authorization", "authorization"),
        ("", ""),
        (b"Authorization", "Authorization"),
        (b"authorization", "authorization"),
        (b"", ""),
        (b"X-Caf\xe9", "X-Café"),
        (b"\xff\xfe", "ÿþ"),
        (1, "1"),
        (None, "None"),
    ],
)
def test_header_name(name: object, expect: str) -> None:
    """Test that `header_name` converts a header name to a string."""

    assert header_name(name) == expect


def test_header_name_decodes_invalid_utf8() -> None:
    """Test that `header_name` decodes bytes that aren't valid UTF-8 or ASCII."""

    name = b"X-\x80\xff"

    with raises(UnicodeDecodeError):
        name.decode("utf-8")

    assert header_name(name) == "X-\x80\xff"
