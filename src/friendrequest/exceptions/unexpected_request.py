import requests


class UnexpectedRequest(BaseException):
    """Raised for a request that `FriendRequest` wasn't expecting."""

    def __init__(
        self,
        request: requests.PreparedRequest,
        problem: str,
    ) -> None:
        """
        Initialise the exception.

        Args:
            request: The unexpected request.
            problem: Human-readable problem with the request.
        """

        super().__init__(request, problem)

        self._problem = problem
        """Human-readable problem with the request."""

        self._request = request
        """The unexpected request."""

    def __repr__(self) -> str:
        """Describe the exception, including the unexpected request."""

        return f"{type(self).__name__}({str(self)!r})"

    def __str__(self) -> str:
        """Convert the exception to a human-readable string."""

        return f"Unexpected {self._request.method} {self._request.url}: {self._problem}"

    @property
    def problem(self) -> str:
        """Human-readable problem with the request."""

        return self._problem

    @property
    def request(self) -> requests.PreparedRequest:
        """The unexpected request."""

        return self._request
