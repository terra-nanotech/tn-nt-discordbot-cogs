"""
Tests for the TNNT Discord bot helper functions.
"""

# Standard Library
from unittest.mock import MagicMock, patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.helper import reverse_absolute, unload_cog
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestUnloadCog(NoSocketsTestCase):
    """
    Test the unload_cog helper function.
    """

    def test_should_remove_cog(self) -> None:
        """
        Test that the unload_cog function removes the specified cog from the bot.

        :return:
        """

        bot = MagicMock()

        unload_cog(bot=bot, cog_name="RecruitMe")

        bot.remove_cog.assert_called_once_with(name="RecruitMe")

    def test_should_handle_remove_exception(self) -> None:
        """
        Test that the unload_cog function handles exceptions raised during cog removal.

        :return:
        """

        bot = MagicMock()
        bot.remove_cog.side_effect = RuntimeError("boom")

        unload_cog(bot=bot, cog_name="RecruitMe")

        bot.remove_cog.assert_called_once_with(name="RecruitMe")


class TestReverseAbsolute(NoSocketsTestCase):
    """
    Test the reverse_absolute helper function.
    """

    def test_should_join_site_url_and_reverse_result(self) -> None:
        """
        Test that the reverse_absolute function joins the SITE_URL with the reversed URL.

        :return:
        """

        with (
            patch(
                "tnnt_discordbot_cogs.helper.settings.SITE_URL",
                "https://auth.example.com",
            ),
            patch("tnnt_discordbot_cogs.helper.reverse", return_value="/recruit/"),
        ):
            result = reverse_absolute(viewname="recruit", args=[1001])

        self.assertEqual(
            first=result,
            second="https://auth.example.com/recruit/",
        )
