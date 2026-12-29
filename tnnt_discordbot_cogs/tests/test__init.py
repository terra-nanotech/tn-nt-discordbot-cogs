"""
Tests for the package metadata.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs import (
    __app_name__,
    __esi_compatibility_date__,
    __github_url__,
    __package_name__,
    __title__,
    __user_agent__,
    __version__,
)
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestPackageMetadata(NoSocketsTestCase):
    """
    Test the package metadata values exposed by the package.
    """

    def test_should_expose_package_metadata(self) -> None:
        """
        Test that the package metadata values are correctly exposed.

        :return:
        """

        self.assertEqual(first=__title__, second="TN-NT Discordbot Cogs")
        self.assertEqual(first=__package_name__, second="tn-nt-discordbot-cogs")
        self.assertEqual(first=__app_name__, second="tnnt_discordbot_cogs")
        self.assertEqual(first=__version__, second="3.6.0")
        self.assertEqual(first=__esi_compatibility_date__, second="2025-12-16")
        self.assertIn(member="requests/", container=__user_agent__)
        self.assertIn(member=__github_url__, container=__user_agent__)
