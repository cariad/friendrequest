from typing import Any

from ..call import Call
from ..describe import NO_JSON, describe_exception, describe_response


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

    def with_exception(self, exception: Exception | type[Exception]) -> None:
        """
        Describe the exception that this call raises instead of responding.

        Use this to test how your code handles a request that fails before any
        response arrives, like a refused connection or a timeout.

        The request is still held to every expectation first. A request that isn't
        expected raises `UnexpectedRequest`, not this exception, and this call stays
        expected.

        The call is used up when it raises, so the next request is held to the next
        expected call. To test a retry, expect the call again and describe what the
        retry gets.

        An exception is raised exactly as it's given here, so a test can check for it
        by identity. Give each call its own exception, because one that's shared keeps
        the traceback of every call that raised it.

        `requests` sets the `request` of the exception that it raises for a failed
        connection or a timeout, but nothing sets it here.

        This replaces any response described with `with_response`, and the call
        ignores any default response.

        `requests` already raises its own exceptions for a request that it can't
        prepare, like one with an invalid header. A response described with
        `with_response` already raises from `raise_for_status()` and `json()` like a
        real one. Neither needs this.

        Args:
            exception: Exception to raise.

        Raises:
            Exception: The exception class couldn't make an exception with no arguments.
            TypeError: The exception isn't an `Exception` or a class of one.
        """

        self._call.effect = describe_exception("with_exception", exception)

    def with_response(
        self,
        *,
        body: str | None = None,
        json: Any = NO_JSON,
        status: int = 200,
    ) -> None:
        """
        Describe the response to this call.

        Without this or `with_exception`, a call gets the default response if one was
        set with `default_response`, or an empty HTTP 200 response if not.

        This ignores the default completely, so calling it with no arguments always
        gives an empty 200 response.

        This replaces any exception described with `with_exception`.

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

        self._call.effect = describe_response(
            "with_response",
            body=body,
            json=json,
            status=status,
        )
