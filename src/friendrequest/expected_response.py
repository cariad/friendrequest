from dataclasses import dataclass


@dataclass(frozen=True)
class ExpectedResponse:
    """A response to an expected call."""

    content: bytes = b""
    """Encoded body of the response, or empty for no body."""

    content_type: str | None = None
    """Value of the response's `Content-Type` header, or `None` for no header."""

    status: int = 200
    """HTTP status code of the response."""
