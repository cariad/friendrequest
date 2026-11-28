from importlib.metadata import version

import friendrequest


def test_version() -> None:
    """Test that the package version is the installed distribution's version."""

    assert friendrequest.__version__ == version("friendrequest")
