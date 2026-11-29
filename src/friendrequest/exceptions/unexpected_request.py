from typing import Any

import requests


class UnexpectedRequest(requests.ConnectionError):
    """
    Raised for a request that `FriendRequest` wasn't expecting.

    This is a `requests.ConnectionError`, so the code under test handles it like a real
    network failure.
    """

    def __init__(
        self,
        request: requests.Request | requests.PreparedRequest,
        problem: str,
    ) -> None:
        """
        Initialise the exception.

        Args:
            request: The unexpected request.
            problem: Human-readable problem with the request.
        """

        super().__init__(
            problem,
            request=request,
        )

        self._problem = problem

    def __reduce__(self) -> tuple[Any, ...]:
        """Describe how to rebuild the exception when it's pickled or copied."""

        return (
            type(self),
            (self.request, self._problem),
            self.__dict__,
        )

    def __repr__(self) -> str:
        """Describe the exception, including the unexpected request."""

        return f"{type(self).__name__}({str(self)!r})"

    def __str__(self) -> str:
        """Convert the exception to a human-readable string."""

        request_str = (
            f"{self.request.method} {self.request.url}"
            if self.request
            else "null request"
        )

        return f"Unexpected {request_str}: {self._problem}"
