from pytest import mark

from friendrequest.params import split_params


@mark.parametrize(
    ("url", "expect_url", "expect_params"),
    [
        ("https://example.com/a", "https://example.com/a", {}),
        ("https://example.com/a?", "https://example.com/a", {}),
        (
            "https://example.com/a?b=1&c=2",
            "https://example.com/a",
            {"b": ["1"], "c": ["2"]},
        ),
        (
            "https://example.com/a?b=1&c=2&b=3",
            "https://example.com/a",
            {"b": ["1", "3"], "c": ["2"]},
        ),
        ("https://example.com/a?b=&c", "https://example.com/a", {"b": [""], "c": [""]}),
        (
            "https://example.com/a?b=c+d&e=f%20g%26",
            "https://example.com/a",
            {"b": ["c d"], "e": ["f g&"]},
        ),
        (
            "https://example.com/a%20b?c=d#e",
            "https://example.com/a%20b#e",
            {"c": ["d"]},
        ),
        ("mailto:me@example.com", "mailto:me@example.com", {}),
    ],
)
def test_split_params(
    url: str,
    expect_url: str,
    expect_params: dict[str, list[str]],
) -> None:
    """Test that a URL's decoded query parameters are split from the rest of it."""

    assert split_params(url) == (expect_url, expect_params)
