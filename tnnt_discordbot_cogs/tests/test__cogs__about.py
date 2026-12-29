"""
Tests for the About cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.test import override_settings

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.about import About, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestAbout(NoSocketsTestCase):
    """
    Test the About cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the bot reference is stored correctly in the About cog.

        :return:
        """

        bot = MagicMock()
        cog = About(bot)

        self.assertIs(cog.bot, bot)

    async def test_should_respond_with_auth_link_for_default_entity(self) -> None:
        """
        Test that the About cog responds with the correct auth link for the default entity.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            override_settings(TNNT_TEMPLATE_ENTITY_ID=1),
            patch(
                "tnnt_discordbot_cogs.cogs.about.get_site_url",
                return_value="https://auth.example.com",
            ),
        ):
            await About.about.callback(About(MagicMock()), ctx)

        ctx.defer.assert_awaited_once()
        ctx.respond.assert_awaited_once()
        embed = ctx.respond.await_args.kwargs["embed"]
        self.assertEqual(first=embed.title, second="TN-NT Discord Services")

    async def test_should_add_alliance_logo(self) -> None:
        """
        Test that the About cog adds the alliance logo correctly.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            override_settings(
                TNNT_TEMPLATE_ENTITY_ID=3001, TNNT_TEMPLATE_ENTITY_TYPE="alliance"
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.about.get_site_url",
                return_value="https://auth.example.com",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.about.alliance_logo_url",
                return_value="https://img/alliance.png",
            ) as logo,
        ):
            await About.about.callback(About(MagicMock()), ctx)

        logo.assert_called_once_with(alliance_id=3001, size=256)

    async def test_should_add_corporation_logo(self) -> None:
        """
        Test that the About cog adds the corporation logo correctly.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            override_settings(
                TNNT_TEMPLATE_ENTITY_ID=2001, TNNT_TEMPLATE_ENTITY_TYPE="corporation"
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.about.get_site_url",
                return_value="https://auth.example.com",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.about.corporation_logo_url",
                return_value="https://img/corp.png",
            ) as logo,
        ):
            await About.about.callback(About(MagicMock()), ctx)

        logo.assert_called_once_with(corporation_id=2001, size=256)

    async def test_should_handle_missing_logo_dependency(self) -> None:
        """
        Test that the About cog handles a missing logo dependency gracefully.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            override_settings(
                TNNT_TEMPLATE_ENTITY_ID=3001,
                TNNT_TEMPLATE_ENTITY_TYPE="alliance",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.about.alliance_logo_url",
                side_effect=AttributeError("missing logo dependency"),
            ),
        ):
            await About.about.callback(About(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_should_handle_unknown_entity_type(self) -> None:
        """
        Test that the About cog handles an unknown entity type gracefully.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with override_settings(
            TNNT_TEMPLATE_ENTITY_ID=3001,
            TNNT_TEMPLATE_ENTITY_TYPE="faction",
        ):
            await About.about.callback(About(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing About cog and adds it again.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.about.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="About")
        bot.add_cog.assert_called_once()
