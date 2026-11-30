from ..rules import GlobalRules, HostRules
from .host_expectations import HostExpectations


class GlobalExpectations:
    """Expectations of every request."""

    def __init__(self, rules: GlobalRules) -> None:
        """
        Initialise the global expectations.

        Args:
            rules: Rules to record the expectations in.
        """

        self._rules = rules

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._rules.headers[name] = value

    def host(self, name: str) -> HostExpectations:
        """
        Add or get a host with specific expectations.

        Args:
            name: Host name.

        Returns:
            The host's expectations.
        """

        host_rules = self._rules.hosts.get(name)

        if host_rules is None:
            host_rules = HostRules()
            self._rules.hosts[name] = host_rules

        return HostExpectations(host_rules)
