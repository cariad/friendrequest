from dataclasses import dataclass, field

from requests.structures import CaseInsensitiveDict

from ..call import Call
from .host_rules import HostRules


@dataclass
class GlobalRules:
    """Rules for every request."""

    calls: list[Call] = field(default_factory=list)
    """Remaining calls to expect, in order. Remove a call when it's made."""

    headers: CaseInsensitiveDict[str] = field(default_factory=CaseInsensitiveDict)
    """Headers to expect on every request."""

    hosts: CaseInsensitiveDict[HostRules] = field(default_factory=CaseInsensitiveDict)
    """Rules for requests to specific hosts."""

    def gather_headers(self, host: str) -> CaseInsensitiveDict[str]:
        """
        Gather the expected headers for requests to a host.

        Args:
            host: Case-insensitive host name.

        Returns:
            Headers.
        """

        headers = CaseInsensitiveDict(self.headers)

        if host_rules := self.hosts.get(host):
            headers.update(host_rules.headers)

        return headers
