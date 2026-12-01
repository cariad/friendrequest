from urllib.parse import urlsplit

from ..call import Call
from ..params import Params
from ..request import prepare_request
from ..rules import GlobalRules, HostRules
from .call_expectations import CallExpectations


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
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a request call to this host, over HTTPS.

        Args:
            method: HTTP method.
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        if not path.startswith("/"):
            raise ValueError(f"expected path {path!r} to start with '/'")

        # Preparing normalises the method and URL just like a request's call is, so the
        # two can be compared.
        request = prepare_request(
            method,
            f"https://{self._name}{path}",
            params=params,
        )

        call = Call(
            method=str(request.method),
            url=str(request.url),
        )

        self._rules.calls.append(call)

        return CallExpectations(call)

    def delete(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a DELETE request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "DELETE",
            path,
            params=params,
        )

    def get(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a GET request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "GET",
            path,
            params=params,
        )

    def head(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a HEAD request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "HEAD",
            path,
            params=params,
        )

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request to this host.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._host_rules.headers[name] = value

    def options(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect an OPTIONS request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "OPTIONS",
            path,
            params=params,
        )

    def patch(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a PATCH request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "PATCH",
            path,
            params=params,
        )

    def post(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a POST request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "POST",
            path,
            params=params,
        )

    def put(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a PUT request call to this host, over HTTPS.

        Args:
            path: Path on this host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "PUT",
            path,
            params=params,
        )
