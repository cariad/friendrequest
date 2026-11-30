from urllib.parse import urlsplit

from ..call import Call
from ..request import prepare_request
from ..rules import GlobalRules, HostRules


class HostExpectations:
    """Expectations of requests to a specific host."""

    def __init__(
        self,
        name: str,
        rules: GlobalRules,
    ) -> None:
        """
        Initialise the host expectations.

        Args:
            name: Case-insensitive host name, like `example.com`.
            rules: Global rules to record this host's expectations in.

        Raises:
            requests.RequestException: `requests` couldn't prepare a URL for the host.
            ValueError: The name isn't only a host name.
        """

        url = prepare_request("GET", f"https://{name}/").url

        if urlsplit(str(url)).hostname != name.lower():
            raise ValueError(f"expected {name!r} to be only a host name")

        self._host_rules = rules.hosts.setdefault(name, HostRules())
        """Rules to record this host's own expectations in."""

        self._name = name
        """Host name."""

        self._rules = rules
        """Rules to record this host's expected calls in, in order with every host's."""

    def call(
        self,
        method: str,
        path: str,
    ) -> None:
        """
        Expect a request call to this host, over HTTPS.

        Args:
            method: HTTP method.
            path: Path on this host, starting with a slash, like `/users/me`.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        if not path.startswith("/"):
            raise ValueError(f"expected path {path!r} to start with '/'")

        # Preparing normalises the method and URL just like a request's call is, so the
        # two can be compared.
        request = prepare_request(method, f"https://{self._name}{path}")

        call = Call(
            method=str(request.method),
            url=str(request.url),
        )

        self._rules.calls.append(call)

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request to this host.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._host_rules.headers[name] = value
