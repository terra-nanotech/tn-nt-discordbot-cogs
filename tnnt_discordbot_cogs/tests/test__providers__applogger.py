"""
Tests for the AppLogger provider.
"""

# Standard Library
import logging

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.providers.applogger import AppLogger
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestAppLogger(NoSocketsTestCase):
    """
    Test the AppLogger provider behavior.
    """

    def test_should_prefix_log_messages(self) -> None:
        """
        Test that the AppLogger provider correctly prefixes log messages.

        :return:
        """

        logger = AppLogger(my_logger=logging.getLogger("tnnt_test"))

        message, kwargs = logger.process("Test message", {"extra": {"key": "value"}})

        self.assertEqual(first=message, second="[TN-NT Discordbot Cogs] Test message")
        self.assertEqual(first=kwargs, second={"extra": {"key": "value"}})
