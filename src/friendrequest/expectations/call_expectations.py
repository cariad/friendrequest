import json
from typing import Any

from ..call import Call
from ..expected_response import ExpectedResponse

_NO_BODY: Any = object()
"""Default `body` of `CallExpectations.with_response`, describing no body."""


class CallExpectations:
    """Expectations of a specific request call."""

    def __init__(self, call: Call) -> None:
        """
        Initialise the call expectations.

        Args:
            call: Call to record the expectations in.
        """

        self._call = call
        """Call to record the expectations in."""

    def with_response(
        self,
        *,
        body: Any = _NO_BODY,
        status: int = 200,
    ) -> None:
        """
        Describe the response to this call.

        A call that's never described gets the same response as one described with no
        arguments.

        Args:
            body: JSON-serialisable body. Defaults to no body. `None` is JSON `null`.
            status: HTTP status code.

        Raises:
            TypeError: The body isn't JSON-serialisable.
            ValueError: The body isn't JSON-serialisable.
        """

        # Encoding now reports a body that can't be encoded to the test rather than to
        # the code under test, and ignores any later changes to the body.
        content = b"" if body is _NO_BODY else json.dumps(body).encode()

        self._call.response = ExpectedResponse(
            content=content,
            status=status,
        )
