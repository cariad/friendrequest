from typing import Any

from ..call import Call
from ..describe import NO_JSON, describe_response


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
        json: Any = NO_JSON,
        status: int = 200,
    ) -> None:
        """
        Describe the response to this call.

        Without this, a call gets the default response if one was set with
        `default_response`, or an empty HTTP 200 response if not.

        This ignores the default completely, so calling it with no arguments always
        gives an empty 200 response.

        HEAD requests get the response's headers but no body, like they would from
        a real server.

        Args:
            body: Plain text body. Set either this or `json`, not both. Defaults to no
                body.
            json: JSON-serialisable body. Set either this or `body`, not both. Defaults
                to no body. `None` is JSON `null`.
            status: HTTP status code.

        Raises:
            TypeError: The body isn't a string, or the JSON body isn't
                JSON-serialisable.
            ValueError: Both `body` and `json` are described, the JSON body isn't
                JSON-serialisable, or a body that isn't empty is described for a status
                which can't have one.
        """

        self._call.response = describe_response(
            "with_response",
            body=body,
            json=json,
            status=status,
        )
