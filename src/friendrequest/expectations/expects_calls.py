from abc import ABC, abstractmethod
from typing import Any

from ..describe import NO_JSON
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
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a request call, over HTTPS.

        A call is expected with any body unless `body` or `json` describes one. The
        body is compared as it would go over the wire, so a request that sends it with
        `json=` and one that sends the same JSON with `data=` are both expected.

        Args:
            method: HTTP method.
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

    def delete(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a DELETE request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "DELETE",
            path,
            body=body,
            json=json,
            params=params,
        )

    def get(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a GET request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "GET",
            path,
            body=body,
            json=json,
            params=params,
        )

    def head(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a HEAD request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "HEAD",
            path,
            body=body,
            json=json,
            params=params,
        )

    def options(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect an OPTIONS request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "OPTIONS",
            path,
            body=body,
            json=json,
            params=params,
        )

    def patch(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a PATCH request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "PATCH",
            path,
            body=body,
            json=json,
            params=params,
        )

    def post(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a POST request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "POST",
            path,
            body=body,
            json=json,
            params=params,
        )

    def put(
        self,
        path: str,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        params: Params | None = None,
    ) -> CallExpectations:
        """
        Expect a PUT request call, over HTTPS.

        Args:
            path: Path on the host, starting with a slash, like `/users/me`.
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
            AmbiguousHost: These expectations aren't of a specific host, and there
                isn't exactly one expected host.
            requests.RequestException: `requests` couldn't prepare the call's URL.
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: The path doesn't start with a slash, both `body` and `json`
                are described, or the JSON body isn't JSON-serialisable.
        """

        return self.call(
            "PUT",
            path,
            body=body,
            json=json,
            params=params,
        )
