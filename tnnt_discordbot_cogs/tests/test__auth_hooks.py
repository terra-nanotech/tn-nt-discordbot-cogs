"""
Tests for the Discord cog registration hook.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.auth_hooks import register_cogs
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestRegisterCogs(NoSocketsTestCase):
    """
    Test the Discord cog registration hook.

    This ensures that all custom cogs are correctly registered.
    """

    def test_should_register_all_custom_cogs(self) -> None:
        """
        Test that all custom cogs are registered correctly.

        :return:
        """

        cogs = register_cogs()

        self.assertEqual(first=len(cogs), second=12)
        self.assertIn(member="tnnt_discordbot_cogs.cogs.about", container=cogs)
        self.assertIn(member="tnnt_discordbot_cogs.cogs.where_is", container=cogs)
