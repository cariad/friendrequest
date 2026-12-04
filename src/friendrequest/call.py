from dataclasses import dataclass, field

from .expected_body import ExpectedBody
from .expected_response import ExpectedResponse


@dataclass
class Call:
    """A request call."""

    body: ExpectedBody | None = field(default=None, kw_only=True)
    """
    The body that the request must be made with.

    `None` means the test hasn't described one, so the request can have any body.
    """

    effect: Exception | ExpectedResponse | None = field(default=None, kw_only=True)
    """
    The effect of this call: an exception to raise, or a response to give.

    `None` means the test hasn't described one, so the call gets the default response.
    """

    method: str
    """Upper-case HTTP method of the request's call."""

    url: str
    """URL of the request's call."""
