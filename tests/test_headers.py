from pytest import mark, raises

from friendrequest.headers import normalise_header_name, normalise_header_value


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
def test_normalise_header_name(name: object, expect: str) -> None:
    """Test that `normalise_header_name` converts a header name to a string."""

    assert normalise_header_name(name) == expect


def test_normalise_header_name_decodes_invalid_utf8() -> None:
    """Test that `normalise_header_name` decodes bytes that aren't valid UTF-8."""

    name = b"X-\x80\xff"

    with raises(UnicodeDecodeError):
        name.decode("utf-8")

    assert normalise_header_name(name) == "X-\x80\xff"


@mark.parametrize(
    ("value", "expect"),
    [
        (b"", ""),
        (b"Authorization", "Authorization"),
        (b"X-Caf\xe9", "X-Café"),
        (b"\x80\xff", "\x80\xff"),
        ("", ""),
        ("Authorization", "Authorization"),
        ("X-Café", "X-Café"),
        (1, 1),
        (None, None),
    ],
)
def test_normalise_header_value(value: object, expect: object) -> None:
    """Test that `normalise_header_value` decodes only bytes, as Latin-1."""

    assert normalise_header_value(value) == expect


def test_normalise_header_value_decodes_every_byte() -> None:
    """Test that `normalise_header_value` maps every byte to its code point."""

    actual = normalise_header_value(bytes(range(256)))
    expect = "".join(map(chr, range(256)))
    assert actual == expect
