from types import TracebackType
from typing import Any, Self

import requests

from .exceptions import UnexpectedRequest

_REQUEST_ARGUMENTS = {
    "cookies",
    "data",
    "headers",
    "hooks",
    "json",
    "params",
}
"""
`requests.request` arguments that describe the request, so are passed to
`requests.Request`.

`auth` is left out because preparing a request calls the auth callable, which could
send real requests (to fetch a token, for example).

`files` is left out because preparing a request reads the files to the end, so the code
under test couldn't retry the upload.
"""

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

    Important! `friendrequest` is in early development and test expectations can't be
    created yet. If it feels a bit useless right now, I agree.

    Unexpected requests raise `UnexpectedRequest` (inheriting from
    `requests.ConnectionError`) so the code under test handles them like a real network
    failure.

    Example:
        Create a `FriendRequest` context, then patch it over the `requests` module as
        imported by the code under test.

        ```python
        from unittest.mock import patch

        from friendrequest import FriendRequest
        from my_package.my_module import my_function

        # TODO: Configure `requests` when it's implemented.

        with (
            FriendRequest() as requests,
            patch("my_package.my_module.requests", requests),
        ):
            my_function()
        ```
    """

    def __enter__(self) -> Self:
        """
        Enter a context that checks for unexpected requests when it exits.

        Returns:
            This `FriendRequest`.
        """

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """
        Assert that no unexpected requests were made in the context.

        Args:
            exc_type: Type of the exception raised out of the context, if any.
            exc_value: Exception raised out of the context, if any.
            traceback: Traceback of the exception raised out of the context, if any.

        Raises:
            AssertionError: At least one unexpected request was made.
        """

        # An `UnexpectedRequest` that this instance raised out of the context already
        # reports itself, so only replace it when earlier swallowed requests would
        # otherwise go unreported.
        #
        # An `UnexpectedRequest` from another instance doesn't report this instance's
        # requests, so it never bypasses the assertion.
        if exc_value is self._raised and len(self._unexpected) == 1:
            return

        self.assert_no_unexpected()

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

        self._raised: UnexpectedRequest | None = None
        """The most recent `UnexpectedRequest` raised by this instance."""

        self._unexpected: list[str] = []

    def assert_no_unexpected(self) -> None:
        """
        Assert that no unexpected requests were made.

        Raises:
            AssertionError: At least one unexpected request was made.
        """

        if self._unexpected:
            raise AssertionError("\n".join(self._unexpected))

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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
        """

        return self.request(
            "DELETE",
            url,
            **kwargs,
        )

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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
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
            UnexpectedRequest: The request wasn't expected. Expectations can't be
                created yet, so every request raises this for now.
        """

        if isinstance(method, bytes):
            method = method.decode()

        method = method.upper()

        if isinstance(url, bytes):
            url = url.decode()

        recorded: requests.Request | requests.PreparedRequest = requests.Request(
            method=method,
            url=url,
        )

        try:
            request = requests.Request(
                method=method,
                url=url,
                **{k: v for k, v in kwargs.items() if k in _REQUEST_ARGUMENTS},
            )

            recorded = request
            recorded = request.prepare()
        except (requests.RequestException, TypeError, ValueError):
            # Still record requests that can't be built or prepared, such as an
            # unsupported hook event or a URL without a scheme, so swallowing the error
            # can't hide them.
            pass

        unexpected = UnexpectedRequest(
            recorded,
            "no matching expectation",
        )

        self._unexpected.append(str(unexpected))
        self._raised = unexpected
        raise unexpected
