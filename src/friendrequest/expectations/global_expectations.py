from ..rules import GlobalRules


class GlobalExpectations:
    """Expectations of every request."""

    def __init__(self, rules: GlobalRules) -> None:
        """
        Initialise the global expectations.

        Args:
            rules: Rules to record the expectations in.
        """

        self._rules = rules

    def header(self, name: str, value: str) -> None:
        """
        Expect a header on every request.

        Args:
            name: Case-insensitive header name.
            value: Header value.
        """

        self._rules.headers[name] = value
