from importlib.metadata import version

from .exceptions import UnexpectedRequest
from .friendrequest_class import FriendRequest

__all__ = [
    "FriendRequest",
    "UnexpectedRequest",
]

__version__ = version("friendrequest")
