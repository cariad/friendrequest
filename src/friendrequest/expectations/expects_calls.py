from abc import ABC, abstractmethod

from ..params import Params
from .call_expectations import CallExpectations


class ExpectsCalls(ABC):
    """Base of expectations that request calls can be expected of."""

    @abstractmethod
    def call(
        self,
        method: str,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a request call, over HTTPS.

        Args:
            method: HTTP method.
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

    def delete(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a DELETE request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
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
        Expect a GET request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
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
        Expect a HEAD request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "HEAD",
            path,
            params=params,
        )

    def options(
        self,
        path: str,
        *,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect an OPTIONS request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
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
        Expect a PATCH request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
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
        Expect a POST request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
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
        Expect a PUT request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
            params: Query parameters to expect exactly, in any order, with any in the
                path. A sequence of values repeats a parameter.

        Returns:
            The call's expectations.

        Raises:
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            ValueError: The path doesn't start with a slash.
        """

        return self.call(
            "PUT",
            path,
            params=params,
        )
