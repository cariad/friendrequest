from dataclasses import dataclass


@dataclass
class Call:
    """A request call."""

    method: str
    """Upper-case HTTP method of the request's call."""

    url: str
    """URL of the request's call."""
