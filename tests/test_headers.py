from pytest import mark

from friendrequest.headers import normalise_header_value


@mark.parametrize(
    ("value", "expect"),
    [
        (b"", ""),
        (b"my-api-key", "my-api-key"),
        # 0xE9 is "é" in Latin-1 but isn't valid UTF-8.
        (b"caf\xe9", "café"),
        ("", ""),
        ("my-api-key", "my-api-key"),
        ("café", "café"),
    ],
)
def test_normalise_header_value(value: str | bytes, expect: str) -> None:
    """Test that `normalise_header_value` decodes bytes as Latin-1."""

    assert normalise_header_value(value) == expect


def test_normalise_header_value_decodes_every_byte() -> None:
    """Test that `normalise_header_value` maps every byte to its code point."""

    actual = normalise_header_value(bytes(range(256)))
    expect = "".join(map(chr, range(256)))
    assert actual == expect
