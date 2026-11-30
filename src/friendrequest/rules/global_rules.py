from dataclasses import dataclass, field

from requests.structures import CaseInsensitiveDict


@dataclass
class GlobalRules:
    """Rules for every request."""

    headers: CaseInsensitiveDict[str] = field(default_factory=CaseInsensitiveDict)
    """Headers to expect on every request."""

    def gather_headers(self) -> CaseInsensitiveDict[str]:
        """
        Gather the expected headers.

        Returns:
            Headers.
        """

        headers = CaseInsensitiveDict(self.headers)
        return headers
