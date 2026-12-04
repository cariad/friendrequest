from dataclasses import dataclass


@dataclass(frozen=True)
class ExpectedBody:
    """A body that an expected call must be made with."""

    content: bytes
    """
    Encoded body to expect: UTF-8 plain text, or JSON. Empty to expect no body.
    """

    json: bool = False
    """
    Whether to compare the body as a JSON value, so key order and whitespace don't
    matter. If not, the body is compared exactly.
    """
