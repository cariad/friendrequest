from typing import Any

import requests


class FriendResponse(requests.Response):
    """A `requests.Response` that notes why it has no JSON to decode."""

    no_body_reason: str | None = None
    """
    The explanation to attach to the error when `json()` fails.

    `None` when the response has a body.
    """

    def __getstate__(self) -> dict[str, Any]:
        """
        Get the state to pickle, just like `requests.Response.__getstate__`.

        Returns:
            Everything `requests` pickles, plus `no_body_reason`.
        """

        state: dict[str, Any] = super().__getstate__()  # type: ignore[assignment]

        return {
            **state,
            "no_body_reason": self.no_body_reason,
        }

    def json(self, **kwargs: Any) -> Any:
        """
        Decode the JSON body, just like `requests.Response.json`.

        Args:
            **kwargs: Any arguments that `json.loads` accepts.

        Returns:
            The decoded body.

        Raises:
            ValueError: The body isn't JSON. This is the same error `requests` raises
                (a `requests.JSONDecodeError`, except in old versions of `requests`
                that don't have one). If the response has no body, the error also
                carries a note that explains why.
        """

        try:
            return super().json(**kwargs)

        except ValueError as ex:
            if self.no_body_reason:
                ex.add_note(self.no_body_reason)

            raise
