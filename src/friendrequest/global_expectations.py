import requests
from requests.structures import CaseInsensitiveDict

from .queries.headers import assert_headers_are_expected


class GlobalExpectations:
    """Expectations of every request."""

    def __init__(self) -> None:
        """Initialise the global expectations."""

        self._headers: CaseInsensitiveDict[str] = CaseInsensitiveDict()
        """Headers to expect on every request."""

    def assert_request(
        self,
        request: requests.Request | requests.PreparedRequest,
    ) -> None:
        """
        Assert that a request is expected.

        Args:
            request: Request to interrogate.

        Raises:
            UnexpectedRequest: The request is unexpected.
        """

        assert_headers_are_expected(request, self._headers)

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._headers[name] = value
