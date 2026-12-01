from friendrequest.exceptions import AmbiguousHost, UnexpectedRequest


def test_is_an_exception() -> None:
    """Test that `AmbiguousHost` is an `Exception`, unlike `UnexpectedRequest`."""

    assert AmbiguousHost.__bases__ == (Exception,)
    assert not issubclass(UnexpectedRequest, Exception)
