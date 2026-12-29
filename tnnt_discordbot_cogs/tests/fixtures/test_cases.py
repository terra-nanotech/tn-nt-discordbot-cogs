"""
Shared test base classes for the TN-NT Discord bot cog tests.
"""

# Standard Library
import socket

# Alliance Auth
from allianceauth.utils.testing import (
    NoSocketsTestCase as AllianceAuthNoSocketsTestCase,
)
from allianceauth.utils.testing import SocketAccessError

_ORIGINAL_SOCKET = socket.socket


class NoSocketsTestCase(AllianceAuthNoSocketsTestCase):
    """
    Block network sockets while allowing Unix socket pairs for asyncio.
    """

    @staticmethod
    def guard(*args, **kwargs) -> socket.socket:
        """
        Guard function to block network sockets while allowing Unix socket pairs.

        :param args: Arguments passed to the socket constructor
        :param kwargs: Keyword arguments passed to the socket constructor
        :return: A socket object if allowed
        :rtype: socket.socket
        """

        if args and args[0] == socket.AF_UNIX:
            return _ORIGINAL_SOCKET(*args, **kwargs)

        raise SocketAccessError("Attempted to access network")
