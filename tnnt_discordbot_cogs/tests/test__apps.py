"""
Tests for the application config.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.apps import TnntDiscordbotCogsConfig
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestTnntDiscordbotCogsConfig(NoSocketsTestCase):
    """
    Test the application configuration for the TN-NT Discordbot Cogs.
    """

    def test_should_expose_app_config_metadata(self) -> None:
        """
        Test that the application config exposes the correct metadata.

        :return:
        """

        config = TnntDiscordbotCogsConfig(
            app_name="tnnt_discordbot_cogs",
            app_module=__import__("tnnt_discordbot_cogs", fromlist=["*"]),
        )

        self.assertEqual(first=config.name, second="tnnt_discordbot_cogs")
        self.assertEqual(first=config.label, second="tnnt_discordbot_cogs")
        self.assertIn(member="v3.6.0", container=config.verbose_name)
