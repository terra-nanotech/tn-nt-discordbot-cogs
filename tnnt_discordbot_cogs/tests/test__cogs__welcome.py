"""
Tests for the Welcome cog.
"""

# Standard Library
import importlib
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.db import DatabaseError

# Terra Nanotech Discordbot Cogs
# Mock module-level Setting calls before importing the cog.
from tnnt_discordbot_cogs.models.setting import Setting
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


def _setting_get(key):
    """
    Return the appropriate setting value based on the key.

    :param key:
    :return:
    """

    if key in (
        Setting.Field.WELCOME_CHANNEL_AUTHENTICATED.value,
        Setting.Field.WELCOME_CHANNEL_UNAUTHENTICATED.value,
    ):
        return SimpleNamespace(channel=123456)

    return "Member"


with patch.object(Setting, "get_setting", side_effect=_setting_get):
    # Terra Nanotech Discordbot Cogs
    from tnnt_discordbot_cogs.cogs.welcome import Welcome, setup


class TestWelcomeModuleFallback(NoSocketsTestCase):
    """
    Tests for the Welcome module fallback behavior when settings are unavailable.
    """

    def test_database_error_should_use_fallback_settings(self) -> None:
        """
        Test that the Welcome module uses fallback channels and roles when a DatabaseError occurs.

        :return:
        """

        # Terra Nanotech Discordbot Cogs
        import tnnt_discordbot_cogs.cogs.welcome as welcome

        try:
            with patch.object(
                Setting,
                "get_setting",
                side_effect=DatabaseError("settings unavailable"),
            ):
                importlib.reload(welcome)

            self.assertIsNone(welcome.WELCOME_CHANNEL_AUTHENTICATED)
            self.assertIsNone(welcome.WELCOME_CHANNEL_UNAUTHENTICATED)
            self.assertEqual(first=welcome.WELCOME_ROLES_EXCLUDED, second=[])
        finally:
            with patch.object(Setting, "get_setting", side_effect=_setting_get):
                importlib.reload(welcome)


class TestWelcome(NoSocketsTestCase):
    """
    Test the Welcome cog for correct behavior.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Welcome cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Welcome(bot).bot, bot)

    async def test_should_send_authenticated_welcome_message(self) -> None:
        """
        Test that an authenticated welcome message is sent to the appropriate channel.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[SimpleNamespace(name="Member")],
            __str__=lambda self: "William Riker",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = SimpleNamespace(
            message="Welcome {user_mention} to {guild_name}: {auth_url}"
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=True,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.get_site_url",
                return_value="https://auth.example.com",
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_awaited_once()

    async def test_should_send_unauthenticated_welcome_message(self) -> None:
        """
        Test that an unauthenticated welcome message is sent to the appropriate channel.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1002>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = SimpleNamespace(
            message="Welcome {user_mention}"
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=False,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.get_site_url",
                return_value="https://auth.example.com",
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the Welcome cog and adds it to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.welcome.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Welcome")
        bot.add_cog.assert_called_once()


class TestWelcomeAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches of the Welcome cog for correct behavior.
    """

    async def test_should_handle_authentication_check_exception(self) -> None:
        """
        Test that the Welcome cog handles exceptions during the authentication check.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = SimpleNamespace(
            message="Welcome {user_mention}"
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                side_effect=RuntimeError("boom"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.get_site_url",
                return_value="https://auth.example.com",
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_awaited_once()

    async def test_should_handle_missing_welcome_message(self) -> None:
        """
        Test that the Welcome cog handles the case when no welcome message is found.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = None

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=False,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_not_awaited()

    async def test_should_ignore_excluded_authenticated_role(self) -> None:
        """
        Test that the Welcome cog ignores members with excluded authenticated roles.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[SimpleNamespace(name="Bot")],
            __str__=lambda self: "Wesley Crusher",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = SimpleNamespace(message="Welcome")

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=True,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_not_awaited()

    async def test_should_handle_authenticated_message_exception(self) -> None:
        """
        Test that the Welcome cog handles exceptions when retrieving an authenticated welcome message.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[SimpleNamespace(name="Member")],
            __str__=lambda self: "Wesley Crusher",
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=True,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects.filter",
                side_effect=RuntimeError("boom"),
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

    async def test_should_handle_missing_unauthenticated_message(self) -> None:
        """
        Test that the Welcome cog handles the case when no unauthenticated welcome message is found.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        message_qs = MagicMock()
        message_qs.filter.return_value = message_qs
        message_qs.order_by.return_value = message_qs
        message_qs.first.return_value = None

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=False,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", message_qs
            ),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        channel.send.assert_not_awaited()

    async def test_should_use_integer_authenticated_channel(self) -> None:
        """
        Test that the Welcome cog uses the integer ID for the authenticated channel.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[SimpleNamespace(name="Member")],
            __str__=lambda self: "William Riker",
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.order_by.return_value = qs
        qs.first.return_value = SimpleNamespace(message="Welcome")

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=True,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WELCOME_CHANNEL_AUTHENTICATED",
                123456,
            ),
            patch("tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", qs),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        guild.get_channel.assert_called_with(123456)

    async def test_should_use_integer_unauthenticated_channel(self) -> None:
        """
        Test that the Welcome cog uses the integer ID for the unauthenticated channel.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.order_by.return_value = qs
        qs.first.return_value = SimpleNamespace(message="Welcome")

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=False,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.WELCOME_CHANNEL_UNAUTHENTICATED",
                123456,
            ),
            patch("tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", qs),
        ):
            await Welcome(MagicMock()).on_member_join(member)

        guild.get_channel.assert_called_with(123456)

    async def test_should_handle_authenticated_index_error(self) -> None:
        """
        Test that the Welcome cog handles an IndexError when retrieving an authenticated welcome message.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[SimpleNamespace(name="Member")],
            __str__=lambda self: "William Riker",
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.order_by.return_value = qs
        qs.first.side_effect = IndexError

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=True,
            ),
            patch("tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", qs),
        ):
            await Welcome(MagicMock()).on_member_join(member)

    async def test_should_handle_unauthenticated_index_error(self) -> None:
        """
        Test that the Welcome cog handles an IndexError when retrieving an unauthenticated welcome message.

        :return:
        """

        channel = SimpleNamespace(send=AsyncMock())
        guild = SimpleNamespace(
            id=1,
            name="Starfleet",
            system_channel=channel,
            get_channel=MagicMock(return_value=channel),
        )
        member = SimpleNamespace(
            guild=guild,
            mention="<@1001>",
            roles=[],
            __str__=lambda self: "Wesley Crusher",
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.order_by.return_value = qs
        qs.first.side_effect = IndexError

        with (
            patch("tnnt_discordbot_cogs.cogs.welcome.asyncio.sleep", new=AsyncMock()),
            patch(
                "tnnt_discordbot_cogs.cogs.welcome.is_user_authenticated",
                return_value=False,
            ),
            patch("tnnt_discordbot_cogs.cogs.welcome.WelcomeMessage.objects", qs),
        ):
            await Welcome(MagicMock()).on_member_join(member)
