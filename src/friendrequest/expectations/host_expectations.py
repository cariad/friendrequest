from typing import Any
from urllib.parse import urlsplit

from ..call import Call
from ..describe import NO_JSON, describe_body, describe_response
from ..exceptions import AmbiguousHost
from ..params import Params
from ..request import prepare_request
from ..rules import GlobalRules, HostRules
from .call_expectations import CallExpectations
from .expects_calls import ExpectsCalls


class HostExpectations(ExpectsCalls):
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
            AmbiguousHost: Adding this host would make ambiguous which host that
                existing calls are for.
            requests.RequestException: `requests` couldn't prepare a URL for the host.
            ValueError: The name isn't only a host name.
        """

        url = prepare_request("GET", f"https://{name}/").url

        if urlsplit(str(url)).hostname != name.lower():
            raise ValueError(f"expected {name!r} to be only a host name")

        if rules.hosts_locked and name not in rules.hosts:
            only = ", ".join([repr(host) for host in rules.hosts])

            msg = (
                f"can't expect host {name!r} because a call without a host made "
                f"{only} the only host"
            )

            raise AmbiguousHost(msg)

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
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a request call to this host, over HTTPS.

        Args:
            method: HTTP method.
            path: Path on this host, starting with a slash, like `/users/me`.
            body: Plain text body to expect exactly. Set either this or `json`, not
                both. An empty string expects no body. Defaults to any body.
            json: JSON-serialisable body to expect, compared as a value so key order
                and whitespace don't matter. Set either this or `body`, not both.
                Defaults to any body. `None` is JSON `null`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        if not path.startswith("/"):
            raise ValueError(f"expected path {path!r} to start with '/'")

        expect_body = describe_body(
            body=body,
            json=json,
        )

        # Preparing normalises the method and URL just like a request's call is, so the
        # two can be compared.
        request = prepare_request(
            method,
            f"https://{self._name}{path}",
            params=params,
        )

        call = Call(
            body=expect_body,
            method=str(request.method),
            url=str(request.url),
        )

        self._rules.calls.append(call)

        return CallExpectations(call)

    def default_response(
        self,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
    ) -> None:
        """
        Set the default response for this host's calls.

        Args:
            body: Plain text body. Set either this or `json`, not both. Defaults to no
                body.
            json: JSON-serialisable body. Set either this or `body`, not both. Defaults
                to no body. `None` is JSON `null`.

        Raises:
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: Both `body` and `json` are described, or the JSON body isn't
                JSON-serialisable.
        """

        self._host_rules.response = describe_response(
            "default_response",
            body=body,
            json=json,
        )

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request to this host.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._host_rules.headers[name] = value
