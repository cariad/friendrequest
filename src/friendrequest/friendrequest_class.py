from typing import Any
from urllib.parse import urlsplit

import requests

from .exceptions import MissedCalls
from .expectations import GlobalExpectations
from .queries import assert_request_is_expected
from .request import prepare_request
from .response import make_response
from .rules import GlobalRules

_UNSUPPORTED = {
    "adapters",
    "api",
    "packages",
    "Session",
    "session",
    "sessions",
    "urllib3",
}
"""
`requests` attributes that aren't forwarded because they could send real requests.
"""


class FriendRequest:
    """
    A friendly stand-in for the `requests` module in code under test.

    Example:
        Create a `FriendRequest`, then patch it over the `requests` module as imported
        by the code under test.

        ```python
        from unittest.mock import patch

        from friendrequest import FriendRequest
        from my_package.my_module import my_function

        requests = FriendRequest()

        requests.expect.header("Authorization", "my-api-key")
        requests.expect.host("example.com")

        requests.expect.get("/me").with_response(
            json={"name": "Alice"},
        )

        requests.expect.get("/friends", params={"page": 2}).with_response(
            json=[{"name": "Bob"}],
        )

        requests.expect.post(
            "/friends",
            json={"name": "Carol"},
        ).with_response(
            json={"name": "Carol"},
            status=201,
        )

        with patch("my_package.my_module.requests", requests):
            my_function()

        requests.assert_all_called()
        ```
    """

    def __getattr__(self, name: str) -> Any:
        """
        Forward attributes that `FriendRequest` doesn't define to `requests`.

        Args:
            name: Attribute name.

        Returns:
            The `requests` module's attribute.

        Raises:
            AttributeError: The attribute isn't supported or doesn't exist.
        """

        if name in _UNSUPPORTED:
            raise AttributeError(f"friendrequest doesn't support requests.{name} yet")

        return getattr(requests, name)

    def __init__(self) -> None:
        """Initialise the `FriendRequest`."""

        self._rules = GlobalRules()
        """Rules to hold every request to."""

        self._expect = GlobalExpectations(self._rules)
        """Expectations of every request."""

    def assert_all_called(self) -> None:
        """
        Assert that every expected call was made.

        Raises:
            MissedCalls: Some expected calls were never made.
        """

        if self._rules.calls:
            raise MissedCalls(self._rules.calls)

    def delete(
        self,
        url: str | bytes,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.delete`.

        Args:
            url: URL of the request.
            **kwargs: Any other arguments that `requests.delete` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "DELETE",
            url,
            **kwargs,
        )

    @property
    def expect(self) -> GlobalExpectations:
        """Expectations of every request."""

        return self._expect

    def get(
        self,
        url: str | bytes,
        params: Any = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.get`.

        Args:
            url: URL of the request.
            params: Query string parameters.
            **kwargs: Any other arguments that `requests.get` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "GET",
            url,
            params=params,
            **kwargs,
        )

    def head(
        self,
        url: str | bytes,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.head`.

        Args:
            url: URL of the request.
            **kwargs: Any other arguments that `requests.head` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "HEAD",
            url,
            **kwargs,
        )

    def options(
        self,
        url: str | bytes,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.options`.

        Args:
            url: URL of the request.
            **kwargs: Any other arguments that `requests.options` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "OPTIONS",
            url,
            **kwargs,
        )

    def patch(
        self,
        url: str | bytes,
        data: Any = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.patch`.

        Args:
            url: URL of the request.
            data: Body of the request.
            **kwargs: Any other arguments that `requests.patch` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "PATCH",
            url,
            data=data,
            **kwargs,
        )

    def post(
        self,
        url: str | bytes,
        data: Any = None,
        json: Any = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.post`.

        Args:
            url: URL of the request.
            data: Body of the request.
            json: JSON-serialisable body of the request.
            **kwargs: Any other arguments that `requests.post` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "POST",
            url,
            data=data,
            json=json,
            **kwargs,
        )

    def put(
        self,
        url: str | bytes,
        data: Any = None,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.put`.

        Args:
            url: URL of the request.
            data: Body of the request.
            **kwargs: Any other arguments that `requests.put` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        return self.request(
            "PUT",
            url,
            data=data,
            **kwargs,
        )

    def request(
        self,
        method: str | bytes,
        url: str | bytes,
        **kwargs: Any,
    ) -> requests.Response:
        """
        Patch for `requests.request`.

        Args:
            method: HTTP method.
            url: URL of the request.
            **kwargs: Any other arguments that `requests.request` accepts.

        Returns:
            The response to the request.

        Raises:
            Exception: The expected call was described with `with_exception`.
            UnexpectedRequest: The request wasn't expected.
        """

        request = prepare_request(method, url, **kwargs)
        assert_request_is_expected(request, self._rules)

        call = self._rules.calls.pop(0)

        if isinstance(call.effect, Exception):
            raise call.effect

        expected = call.effect

        if expected is None:
            host = urlsplit(str(request.url)).hostname or ""
            expected = self._rules.gather_response(host)

        return make_response(
            request,
            expected,
            described=call.effect is not None,
            stream=bool(kwargs.get("stream")),
        )
