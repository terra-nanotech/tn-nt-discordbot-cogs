"""
Tests for the Honeypot cog.
"""

# Standard Library
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.honeypot import Honeypot, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestHoneypot(NoSocketsTestCase):
    """
    Tests for the Honeypot cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Honeypot cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Honeypot(bot).bot, bot)

    async def test_should_ignore_bot_messages(self) -> None:
        """
        Test that the Honeypot cog ignores messages from bot authors.

        :return:
        """

        message = SimpleNamespace(author=SimpleNamespace(bot=True))

        await Honeypot(MagicMock()).ban_user(message)

    async def test_should_ignore_user_class_authors(self) -> None:
        """
        Test that the Honeypot cog ignores messages from authors of the user class.

        :return:
        """

        message = SimpleNamespace(author=MagicMock(), channel=SimpleNamespace(id=999))

        with patch(
            "tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting",
            return_value=SimpleNamespace(values_list=MagicMock(return_value=[])),
        ):
            await Honeypot(MagicMock()).ban_user(message)

    async def test_should_ban_author_in_honeypot_channel(self) -> None:
        """
        Test that the Honeypot cog bans the author in a honeypot channel.

        :return:
        """

        channel = SimpleNamespace(id=123, send=AsyncMock())
        author = SimpleNamespace(
            bot=False,
            id=1001,
            display_name="William Riker",
            ban=AsyncMock(),
        )
        message = SimpleNamespace(
            author=author,
            channel=channel,
            content="Spam",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.return_value = channel

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                None,
            ]
            await Honeypot(bot).ban_user(message)

        message.delete.assert_awaited_once()
        author.ban.assert_awaited_once()

    async def test_should_allow_admin_author(self) -> None:
        """
        Test that the Honeypot cog allows messages from admin authors.

        :return:
        """

        channel = SimpleNamespace(id=123, send=AsyncMock())
        author = SimpleNamespace(
            bot=False, id=42, display_name="Jean Luc Picard", ban=AsyncMock()
        )
        message = SimpleNamespace(
            author=author,
            channel=channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.return_value = channel

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[42]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                None,
            ]
            await Honeypot(bot).ban_user(message)

        author.ban.assert_not_awaited()
        channel.send.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing Honeypot cog and adds a new one.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.honeypot.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Honeypot")
        bot.add_cog.assert_called_once()


class TestHoneypotAdditionalBranches(NoSocketsTestCase):
    """
    Tests for additional branches of the Honeypot cog.
    """

    async def test_should_report_admin_violation_when_report_channel_configured(
        self,
    ) -> None:
        """
        Test that the Honeypot cog reports an admin violation when a report channel is configured.

        :return:
        """

        origin_channel = SimpleNamespace(id=123, send=AsyncMock())
        report_channel = SimpleNamespace(id=456, send=AsyncMock())
        author = SimpleNamespace(
            bot=False, id=42, display_name="Jean Luc Picard", ban=AsyncMock()
        )
        message = SimpleNamespace(
            author=author,
            channel=origin_channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.side_effect = lambda channel_id: (
            report_channel if channel_id == 456 else origin_channel
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[42]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                SimpleNamespace(channel=456),
                SimpleNamespace(channel=456),
            ]
            await Honeypot(bot).ban_user(message)

        report_channel.send.assert_awaited_once()

    async def test_should_handle_ban_exception_and_still_send_yeet_message(
        self,
    ) -> None:
        """
        Test that the Honeypot cog handles a ban exception and still sends a yeet message.

        :return:
        """

        channel = SimpleNamespace(id=123, send=AsyncMock())
        author = SimpleNamespace(
            bot=False,
            id=1001,
            display_name="William Riker",
            ban=AsyncMock(side_effect=RuntimeError("ban failed")),
        )
        message = SimpleNamespace(
            author=author,
            channel=channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.return_value = channel

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                None,
            ]
            await Honeypot(bot).ban_user(message)

        channel.send.assert_awaited()

    async def test_should_ignore_exact_user_class_author(self) -> None:
        """
        Test that the Honeypot cog ignores messages from authors of the exact User class.

        :return:
        """

        class UserAuthor:
            """
            Represents a mock User author for testing purposes.
            """

            bot = False

        message = SimpleNamespace(author=UserAuthor(), channel=SimpleNamespace(id=123))

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.User", UserAuthor),
            patch(
                "tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting",
                return_value=SimpleNamespace(values_list=MagicMock(return_value=[123])),
            ),
        ):
            await Honeypot(MagicMock()).ban_user(message)

    async def test_should_report_banned_user_when_report_channel_configured(
        self,
    ) -> None:
        """
        Test that the Honeypot cog reports a banned user when a report channel is configured.

        :return:
        """

        origin_channel = SimpleNamespace(id=123, send=AsyncMock())
        report_channel = SimpleNamespace(id=456, send=AsyncMock())
        author = SimpleNamespace(
            bot=False,
            id=1001,
            display_name="Wesley Crusher",
            ban=AsyncMock(),
        )
        message = SimpleNamespace(
            author=author,
            channel=origin_channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.side_effect = lambda channel_id: (
            report_channel if channel_id == 456 else origin_channel
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                SimpleNamespace(channel=456),
                SimpleNamespace(channel=456),
            ]
            await Honeypot(bot).ban_user(message)

        report_channel.send.assert_awaited_once()

    async def test_should_handle_report_send_exception(self) -> None:
        """
        Test that the Honeypot cog handles exceptions when sending a report message.

        :return:
        """

        origin_channel = SimpleNamespace(id=123, send=AsyncMock())
        report_channel = SimpleNamespace(
            id=456,
            send=AsyncMock(side_effect=RuntimeError("boom")),
        )
        author = SimpleNamespace(
            bot=False,
            id=1001,
            display_name="Wesley Crusher",
            ban=AsyncMock(),
        )
        message = SimpleNamespace(
            author=author,
            channel=origin_channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.side_effect = lambda channel_id: (
            report_channel if channel_id == 456 else origin_channel
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                SimpleNamespace(channel=456),
                SimpleNamespace(channel=456),
            ]
            await Honeypot(bot).ban_user(message)

        report_channel.send.assert_awaited_once()

    async def test_should_handle_yeet_send_exception(self) -> None:
        """
        Test that the Honeypot cog handles exceptions when sending a yeet message.

        :return:
        """

        channel = SimpleNamespace(
            id=123,
            send=AsyncMock(side_effect=RuntimeError("boom")),
        )
        author = SimpleNamespace(
            bot=False,
            id=1001,
            display_name="Wesley Crusher",
            ban=AsyncMock(),
        )
        message = SimpleNamespace(
            author=author,
            channel=channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.return_value = channel

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                None,
            ]
            await Honeypot(bot).ban_user(message)

        channel.send.assert_awaited_once()

    async def test_should_handle_admin_report_send_exception(self) -> None:
        """
        Test that the Honeypot cog handles exceptions when sending an admin report message.

        :return:
        """

        origin_channel = SimpleNamespace(id=123, send=AsyncMock())
        report_channel = SimpleNamespace(
            id=456, send=AsyncMock(side_effect=RuntimeError("boom"))
        )
        author = SimpleNamespace(
            bot=False, id=42, display_name="Jean Luc Picard", ban=AsyncMock()
        )
        message = SimpleNamespace(
            author=author,
            channel=origin_channel,
            content="test",
            created_at=datetime(2026, 1, 1),
            guild=SimpleNamespace(name="Starfleet"),
            delete=AsyncMock(),
        )
        bot = MagicMock()
        bot.get_channel.side_effect = lambda channel_id: (
            report_channel if channel_id == 456 else origin_channel
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.honeypot.Setting.get_setting") as setting,
            patch("tnnt_discordbot_cogs.cogs.honeypot.get_admins", return_value=[42]),
        ):
            setting.side_effect = [
                SimpleNamespace(values_list=MagicMock(return_value=[123])),
                SimpleNamespace(channel=456),
                SimpleNamespace(channel=456),
            ]
            await Honeypot(bot).ban_user(message)

        report_channel.send.assert_awaited_once()
