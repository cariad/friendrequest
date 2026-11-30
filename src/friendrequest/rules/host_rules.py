from dataclasses import dataclass, field

from requests.structures import CaseInsensitiveDict


@dataclass
class HostRules:
    """Rules for requests to a specific host."""

    headers: CaseInsensitiveDict[str] = field(default_factory=CaseInsensitiveDict)
    """Headers to expect on every request to this host."""
