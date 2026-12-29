"""
Tests for the ESI client provider.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.providers.esi_client import esi
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestEsiClient(NoSocketsTestCase):
    """
    Test the ESI client provider behavior.
    """

    def test_should_be_configured_for_location_operations(self) -> None:
        """
        Test that the ESI client provider is configured for location operations.

        :return:
        """

        self.assertIsNotNone(esi)
