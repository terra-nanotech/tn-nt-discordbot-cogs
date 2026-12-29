"""
Tests for the Models cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.models import Models, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestModelsCog(NoSocketsTestCase):
    """
    Tests for the Models cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Models cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Models(bot).bot, bot)

    def test_channel_name_should_include_category(self) -> None:
        """
        Test that the channel_name method includes the category in the channel name.

        :return:
        """

        category = SimpleNamespace(name="Operations")
        guild = SimpleNamespace(categories=[category])
        channel = SimpleNamespace(
            guild=guild, category_id=1, name="fleet", type=SimpleNamespace(name="text")
        )

        with patch("tnnt_discordbot_cogs.cogs.models.du_get", return_value=category):
            name = Models.channel_name(channel)

        self.assertEqual(first=name, second="Operations » #fleet")

    def test_channel_name_should_not_prefix_category_channel(self) -> None:
        """
        Test that the channel_name method does not prefix category channels with the category name.

        :return:
        """

        guild = SimpleNamespace(categories=[])
        channel = SimpleNamespace(
            guild=guild,
            category_id=1,
            name="Operations",
            type=SimpleNamespace(name="category"),
        )

        self.assertEqual(first=Models.channel_name(channel), second="Operations")

    async def test_populate_models_should_update_server_and_channels(self) -> None:
        """
        Test that the populate_models method updates the server and channels correctly.

        :return:
        """

        channel = SimpleNamespace(
            id=123, name="fleet", type=SimpleNamespace(name="text")
        )
        guild = SimpleNamespace(id=1, name="Starfleet", channels=[channel])
        ctx = SimpleNamespace(
            guild=guild,
            respond=AsyncMock(),
            followup=SimpleNamespace(send=AsyncMock()),
        )

        server = SimpleNamespace()
        with (
            patch("tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create"),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.get",
                return_value=server,
            ),
            patch("tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create"),
            patch.object(Models, "channel_name", return_value="#fleet"),
        ):
            await Models.populate_models.callback(Models(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()
        ctx.followup.send.assert_awaited_once()

    async def test_populate_models_should_handle_server_update_exception(self) -> None:
        """
        Test that the populate_models method handles exceptions during server update correctly.

        :return:
        """

        guild = SimpleNamespace(id=1, name="Starfleet", channels=[])
        ctx = SimpleNamespace(
            guild=guild,
            respond=AsyncMock(),
            followup=SimpleNamespace(send=AsyncMock()),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create",
                side_effect=RuntimeError("boom"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.get",
                return_value=SimpleNamespace(),
            ),
        ):
            await Models.populate_models.callback(Models(MagicMock()), ctx)

        ctx.followup.send.assert_awaited_once()

    async def test_populate_models_should_handle_channel_exception(self) -> None:
        """
        Test that the populate_models method handles exceptions during channel update correctly.

        :return:
        """

        channel = SimpleNamespace(
            id=123, name="fleet", type=SimpleNamespace(name="text")
        )
        guild = SimpleNamespace(id=1, name="Starfleet", channels=[channel])
        ctx = SimpleNamespace(
            guild=guild, respond=AsyncMock(), followup=SimpleNamespace(send=AsyncMock())
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create"),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.get",
                return_value=SimpleNamespace(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create",
                side_effect=RuntimeError("boom"),
            ),
        ):
            await Models.populate_models.callback(Models(MagicMock()), ctx)

        ctx.followup.send.assert_awaited_once()

    async def test_channel_delete_should_delete_entry(self) -> None:
        """
        Test that the on_guild_channel_delete method deletes the channel entry correctly.

        :return:
        """

        channel = SimpleNamespace(id=123)

        with patch("tnnt_discordbot_cogs.cogs.models.Channels.objects.get") as get:
            await Models(MagicMock()).on_guild_channel_delete(channel)

        get.return_value.delete.assert_called_once()

    async def test_channel_delete_should_handle_generic_exception(self) -> None:
        """
        Test that the on_guild_channel_delete method handles generic exceptions correctly.

        :return:
        """

        channel = SimpleNamespace(id=123)

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Channels.objects.get",
            side_effect=RuntimeError("boom"),
        ):
            await Models(MagicMock()).on_guild_channel_delete(channel)

    async def test_channel_create_should_create_entry(self) -> None:
        """
        Test that the on_guild_channel_create method creates the channel entry correctly.

        :return:
        """

        channel = SimpleNamespace(id=123, guild=SimpleNamespace(id=1))

        with (
            patch.object(Models, "channel_name", return_value="#fleet"),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.get",
                return_value=SimpleNamespace(),
            ),
            patch("tnnt_discordbot_cogs.cogs.models.Channels.objects.create") as create,
        ):
            await Models(MagicMock()).on_guild_channel_create(channel)

        create.assert_called_once()

    async def test_channel_update_should_update_entry(self) -> None:
        """
        Test that the on_guild_channel_update method updates the channel entry correctly.

        :return:
        """

        channel = SimpleNamespace(
            id=123,
            type=SimpleNamespace(name="text"),
            guild=SimpleNamespace(channels=[]),
        )

        with (
            patch.object(Models, "channel_name", return_value="#fleet"),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create"
            ) as update,
        ):
            await Models(MagicMock()).on_guild_channel_update(None, channel)

        update.assert_called_once()

    async def test_channel_update_should_handle_exception(self) -> None:
        """
        Test that the on_guild_channel_update method handles exceptions correctly.

        :return:
        """

        channel = SimpleNamespace(id=123, type=SimpleNamespace(name="text"))

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create",
            side_effect=RuntimeError("boom"),
        ):
            await Models(MagicMock()).on_guild_channel_update(None, channel)

    async def test_guild_update_should_update_name_when_changed(self) -> None:
        """
        Test that the on_guild_update method updates the server name correctly when it changes.

        :return:
        """

        before = SimpleNamespace(id=1, name="Old")
        after = SimpleNamespace(id=1, name="New")

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create"
        ) as update:
            await Models(MagicMock()).on_guild_update(before, after)

        update.assert_called_once_with(server=1, defaults={"name": "New"})

    async def test_guild_update_should_handle_update_exception(self) -> None:
        """
        Test that the on_guild_update method handles exceptions correctly.

        :return:
        """

        before = SimpleNamespace(id=1, name="Old")
        after = SimpleNamespace(id=1, name="New")

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create",
            side_effect=RuntimeError("boom"),
        ):
            await Models(MagicMock()).on_guild_update(before, after)

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the cog and adds it to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.models.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Models")
        bot.add_cog.assert_called_once()


class TestModelsAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches of the Models cog listeners.
    """

    async def test_channel_delete_should_handle_missing_channel(self) -> None:
        """
        Test that the on_guild_channel_delete method handles missing channels correctly.

        :return:
        """

        # Django
        from django.core.exceptions import ObjectDoesNotExist

        channel = SimpleNamespace(id=123)

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Channels.objects.get",
            side_effect=ObjectDoesNotExist,
        ):
            await Models(MagicMock()).on_guild_channel_delete(channel)

    async def test_channel_create_should_handle_exception(self) -> None:
        """
        Test that the on_guild_channel_create method handles exceptions correctly.

        :return:
        """

        channel = SimpleNamespace(id=123, guild=SimpleNamespace(id=1))

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Channels.objects.create",
            side_effect=RuntimeError("boom"),
        ):
            await Models(MagicMock()).on_guild_channel_create(channel)

    async def test_channel_update_category_should_update_subchannels(self) -> None:
        """
        Test that the on_guild_channel_update method updates subchannels when a category changes.

        :return:
        """

        subchannel = SimpleNamespace(
            id=456,
            category_id=123,
            type=SimpleNamespace(name="text"),
            guild=MagicMock(),
        )
        category = SimpleNamespace(
            id=123,
            type=SimpleNamespace(name="category"),
            guild=SimpleNamespace(channels=[subchannel]),
        )

        with (
            patch.object(Models, "channel_name", side_effect=["Category", "#sub"]),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create"
            ) as update,
        ):
            await Models(MagicMock()).on_guild_channel_update(None, category)

        self.assertGreaterEqual(a=update.call_count, b=2)

    async def test_guild_update_should_ignore_same_name(self) -> None:
        """
        Test that the on_guild_update method ignores updates when the guild name hasn't changed.

        :return:
        """

        guild = SimpleNamespace(id=1, name="Starfleet")

        with patch(
            "tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create"
        ) as update:
            await Models(MagicMock()).on_guild_update(guild, guild)

        update.assert_not_called()

    async def test_populate_models_should_skip_category_channel(self) -> None:
        """
        Test that the populate_models method skips category channels.

        :return:
        """

        channel = SimpleNamespace(
            id=123, name="Operations", type=SimpleNamespace(name="category")
        )
        guild = SimpleNamespace(id=1, name="Starfleet", channels=[channel])
        ctx = SimpleNamespace(
            guild=guild, respond=AsyncMock(), followup=SimpleNamespace(send=AsyncMock())
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.models.Servers.objects.update_or_create"),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Servers.objects.get",
                return_value=SimpleNamespace(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.models.Channels.objects.update_or_create"
            ) as update,
        ):
            await Models.populate_models.callback(Models(MagicMock()), ctx)

        update.assert_not_called()
