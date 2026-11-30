from dataclasses import dataclass


@dataclass(frozen=True)
class ExpectedResponse:
    """A response to an expected call."""

    content: bytes = b""
    """JSON-encoded body of the response, or empty for no body."""

    status: int = 200
    """HTTP status code of the response."""
