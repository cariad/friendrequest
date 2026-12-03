from importlib.metadata import version

from .exceptions import MissedCalls, UnexpectedRequest
from .friendrequest_class import FriendRequest

__all__ = [
    "FriendRequest",
    "MissedCalls",
    "UnexpectedRequest",
]

__version__ = version("friendrequest")
