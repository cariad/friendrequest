from collections.abc import Sequence

from ..call import Call


class MissedCalls(AssertionError):
    """Raised by `FriendRequest.assert_all_called` for expected calls never made."""

    def __init__(self, calls: Sequence[Call]) -> None:
        """
        Initialise the exception.

        Args:
            calls: The expected calls that were never made, in expected order.
        """

        calls = tuple(calls)

        super().__init__(calls)

        self._calls = calls
        """The expected calls that were never made, in expected order."""

    def __repr__(self) -> str:
        """Describe the exception, including the missed calls."""

        return f"{type(self).__name__}({str(self)!r})"

    def __str__(self) -> str:
        """Convert the exception to a human-readable string."""

        count = len(self._calls)

        if count == 1:
            summary = "1 expected call was never made:"
        else:
            summary = f"{count} expected calls were never made:"

        lines = [f"  {call.method} {call.url}" for call in self._calls]

        return "\n".join([summary, *lines])

    @property
    def calls(self) -> tuple[Call, ...]:
        """The expected calls that were never made, in expected order."""

        return self._calls
