from ..rules import GlobalRules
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
        """Rules to record the expectations in."""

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
            name: Case-insensitive host name, like `example.com`.

        Returns:
            The host's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare a URL for the host.
            ValueError: The name isn't only a host name.
        """

        return HostExpectations(name, self._rules)
