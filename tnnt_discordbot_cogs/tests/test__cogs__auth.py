"""
Tests for the Auth cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.test import override_settings

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.auth import Auth, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestAuth(NoSocketsTestCase):
    """
    Tests for the Auth cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Auth cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Auth(bot).bot, bot)

    async def test_should_respond_with_auth_link(self) -> None:
        """
        Test that the auth command responds with an authentication link.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            override_settings(TNNT_TEMPLATE_ENTITY_ID=1),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.get_site_url",
                return_value="https://auth.example.com",
            ),
        ):
            await Auth.auth.callback(Auth(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()
        embed = ctx.respond.await_args.kwargs["embed"]
        self.assertEqual(first=embed.title, second="Terra Nanotech Auth")

    async def test_should_add_alliance_logo(self) -> None:
        """
        Test that the auth command adds the alliance logo to the response.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_ID",
                3001,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_TYPE",
                "alliance",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.get_site_url",
                return_value="https://auth.example.com",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.alliance_logo_url",
                return_value="https://img/alliance.png",
            ) as logo,
        ):
            await Auth.auth.callback(Auth(MagicMock()), ctx)

        logo.assert_called_once_with(alliance_id=3001, size=256)

    async def test_should_add_corporation_logo(self) -> None:
        """
        Test that the auth command adds the corporation logo to the response.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_ID",
                2001,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_TYPE",
                "corporation",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.get_site_url",
                return_value="https://auth.example.com",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.corporation_logo_url",
                return_value="https://img/corp.png",
            ) as logo,
        ):
            await Auth.auth.callback(Auth(MagicMock()), ctx)

        logo.assert_called_once_with(corporation_id=2001, size=256)

    async def test_should_handle_missing_logo_dependency(self) -> None:
        """
        Test that the auth command handles a missing logo dependency gracefully.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_ID",
                3001,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_TYPE",
                "alliance",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.alliance_logo_url",
                side_effect=AttributeError("missing logo dependency"),
            ),
        ):
            await Auth.auth.callback(Auth(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_should_handle_unknown_entity_type(self) -> None:
        """
        Test that the auth command handles an unknown entity type gracefully.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_ID",
                3001,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.auth.AppSettings.TNNT_TEMPLATE_ENTITY_TYPE",
                "faction",
            ),
        ):
            await Auth.auth.callback(Auth(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing Auth cog and adds a new one.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.auth.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Auth")
        bot.add_cog.assert_called_once()
