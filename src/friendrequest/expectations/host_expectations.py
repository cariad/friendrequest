from ..rules import HostRules


class HostExpectations:
    """Expectations of requests to a specific host."""

    def __init__(self, rules: HostRules) -> None:
        """
        Initialise the host expectations.

        Args:
            rules: Rules to record this host's expectations in.
        """

        self._rules = rules
        """Rules to record this host's expectations in."""

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request to this host.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._rules.headers[name] = value
