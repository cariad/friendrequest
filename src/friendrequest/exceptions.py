import requests


class UnexpectedRequest(requests.ConnectionError):
    """
    Raised for a request that `FriendRequest` wasn't expecting.

    This is a `requests.ConnectionError`, so the code under test handles it like a real
    network failure.

    `FriendRequest` also records the request, so the test still fails even if the code
    under test swallows this exception.
    """
