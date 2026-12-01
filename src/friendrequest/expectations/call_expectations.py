from json import dumps
from typing import Any

from ..call import Call
from ..expected_response import ExpectedResponse

_NO_JSON: Any = object()
"""Default `json` of `CallExpectations.with_response`, describing no JSON body."""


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
        body: str | None = None,
        json: Any = _NO_JSON,
        status: int = 200,
    ) -> None:
        """
        Describe the response to this call.

        A call that's never described gets the same response as one described with no
        arguments.

        Args:
            body: Plain text body. Set either this or `json`, not both. Defaults to no
                body.
            json: JSON-serialisable body. Set either this or `body`, not both. Defaults
                to no body. `None` is JSON `null`.
            status: HTTP status code.

        Raises:
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: Both `body` and `json` are described, or the JSON body isn't
                JSON-serialisable.
        """

        if body is not None and json is not _NO_JSON:
            msg = "with_response can't describe both `body` and `json`"
            raise ValueError(msg)

        # Encoding now reports a body that can't be encoded to the test rather than to
        # the code under test, and ignores any later changes to the body.
        if body is not None:
            if not isinstance(body, str):
                msg = f"with_response `body` must be a str, not {type(body).__name__}"
                raise TypeError(msg)

            content = body.encode()
            content_type = "text/plain; charset=utf-8"

        elif json is not _NO_JSON:
            content = dumps(json).encode()
            content_type = "application/json"

        else:
            content = b""
            content_type = None

        self._call.response = ExpectedResponse(
            content=content,
            content_type=content_type,
            status=status,
        )
