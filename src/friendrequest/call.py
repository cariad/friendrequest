from dataclasses import dataclass, field

from .expected_response import ExpectedResponse


@dataclass
class Call:
    """A request call."""

    method: str
    """Upper-case HTTP method of the request's call."""

    response: ExpectedResponse | None = field(default=None, kw_only=True)
    """
    The response to this call.

    `None` means the test hasn't set one, so the call gets the default response.
    """

    url: str
    """URL of the request's call."""
