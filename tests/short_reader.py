class ShortReader:
    """A file-like body that returns fewer bytes than asked for, like a socket can."""

    def __init__(self, content: bytes) -> None:
        """
        Initialise the reader.

        Args:
            content: Body to read.
        """

        self._content = content
        """Body still to read."""

    def read(self, size: int) -> bytes:
        """
        Read the next few bytes of the body.

        Args:
            size: Most bytes to read.

        Returns:
            The next three bytes at most, or empty at the end of the body.
        """

        end = min(size, 3)
        chunk = self._content[:end]
        self._content = self._content[end:]
        return chunk
