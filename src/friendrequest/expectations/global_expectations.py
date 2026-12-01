from ..exceptions import AmbiguousHost
from ..params import Params
from ..rules import GlobalRules
from .call_expectations import CallExpectations
from .expects_calls import ExpectsCalls
from .host_expectations import HostExpectations


class GlobalExpectations(ExpectsCalls):
    """Expectations of every request."""

    def __init__(self, rules: GlobalRules) -> None:
        """
        Initialise the global expectations.

        Args:
            rules: Rules to record the expectations in.
        """

        self._rules = rules
        """Rules to record the expectations in."""

    def call(
        self,
        method: str,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a request call to the only expected host, over HTTPS.

        Args:
            method: HTTP method.
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: There isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        if not path.startswith("/"):
            raise ValueError(f"expected path {path!r} to start with '/'")

        hosts = list(self._rules.hosts)

        if not hosts:
            msg = "can't expect a call without a host because no hosts are expected"
            raise AmbiguousHost(msg)

        if len(hosts) > 1:
            names = ", ".join([repr(host) for host in hosts])

            msg = (
                "can't expect a call without a host because several hosts are "
                f"expected: {names}"
            )

            raise AmbiguousHost(msg)

        expectations = self.host(hosts[0]).call(
            method,
            path,
            params=params,
        )

        self._rules.hosts_locked = True

        return expectations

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
            AmbiguousHost: Adding this host would make ambiguous which host that
                existing calls are for.
            requests.RequestException: `requests` couldn't prepare a URL for the host.
            ValueError: The name isn't only a host name.
        """

        return HostExpectations(name, self._rules)
