from dataclasses import dataclass, field

from requests.structures import CaseInsensitiveDict

from ..call import Call
from ..expected_response import ExpectedResponse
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

    hosts_locked: bool = False
    """
    Whether a call has been expected without a host. No host can be added once one
    has, so that the call's host can't become ambiguous.
    """

    response: ExpectedResponse | None = None
    """
    The default response for calls that don't set their own with `with_response` or
    raise an exception.

    `None` means no default has been set, so those calls get an empty response.
    """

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

    def gather_response(self, host: str) -> ExpectedResponse:
        """
        Get the default response for calls to a host.

        Args:
            host: Case-insensitive host name.

        Returns:
            The host's default response if it has one. If not, the global default.
            If there's no global default either, an empty response.
        """

        host_rules = self.hosts.get(host)

        if host_rules and host_rules.response is not None:
            return host_rules.response

        if self.response is not None:
            return self.response

        return ExpectedResponse()
