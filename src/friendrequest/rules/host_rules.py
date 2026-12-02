from dataclasses import dataclass, field

from requests.structures import CaseInsensitiveDict

from ..expected_response import ExpectedResponse


@dataclass
class HostRules:
    """Rules for requests to a specific host."""

    headers: CaseInsensitiveDict[str] = field(default_factory=CaseInsensitiveDict)
    """Headers to expect on every request to this host."""

    response: ExpectedResponse | None = None
    """
    The default response for calls to this host.

    `None` means this host has no default of its own, so the global default is used.
    """
