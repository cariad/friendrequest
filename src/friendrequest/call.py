from dataclasses import dataclass, field

from .expected_response import ExpectedResponse


@dataclass
class Call:
    """A request call."""

    method: str
    """Upper-case HTTP method of the request's call."""

    response: ExpectedResponse = field(default_factory=ExpectedResponse, kw_only=True)
    """Response to the call."""

    url: str
    """URL of the request's call."""
