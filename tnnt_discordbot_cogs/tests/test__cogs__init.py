"""
Tests for the Discord cog package.
"""

# Terra Nanotech Discordbot Cogs
import tnnt_discordbot_cogs.cogs
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestCogsPackage(NoSocketsTestCase):
    """
    Tests for the Discord cog package module.
    """

    def test_should_import_cogs_package(self) -> None:
        """
        Test that the Discord cog package can be imported successfully.

        :return:
        """

        self.assertIsNotNone(obj=tnnt_discordbot_cogs.cogs)
