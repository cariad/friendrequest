from typing import Any, cast

from requests.auth import HTTPBasicAuth, HTTPProxyAuth

_BASIC_AUTH_TYPES = (
    HTTPBasicAuth,
    HTTPProxyAuth,
)
"""
Authentication handler classes whose instances are safe to call while preparing a
request.

An instance only sets an HTTP Basic authentication header (`Authorization` or
`Proxy-Authorization`), so calling it can't send a request.

Subclasses are excluded because they could override `__call__`.
"""


def get_basic_auth(auth: Any) -> tuple[Any, Any] | HTTPBasicAuth | None:
    """
    Return a request's `auth` argument if it describes HTTP Basic authentication.

    HTTP Basic authentication only sets a header, so it's safe to apply while preparing
    a request. Any other authentication handler could send real requests (to fetch a
    token, for example), so this function returns `None` for it.

    Args:
        auth: The `auth` argument passed to `requests.request`, such as a
            `(username, password)` tuple, an authentication handler or `None`.

    Returns:
        `auth` unchanged if it describes HTTP Basic authentication, otherwise `None`.
    """

    # `requests` treats a two-item tuple as a username and password for HTTP Basic
    # authentication.
    if isinstance(auth, tuple) and len(auth) == 2:
        return auth

    if type(auth) in _BASIC_AUTH_TYPES:
        return cast(HTTPBasicAuth, auth)

    return None
