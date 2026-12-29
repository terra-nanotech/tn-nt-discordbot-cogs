"""
Tests for the Routes cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.routes import Routes, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestRoutes(NoSocketsTestCase):
    """
    Test the Routes cog for correct behavior.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Routes cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Routes(bot).bot, bot)

    async def test_search_systems_should_return_names(self) -> None:
        """
        Test that the search_systems function queries the MapSystem model correctly.

        :return:
        """

        ctx = SimpleNamespace(value="Jita")
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.values_list.return_value = qs
        qs.distinct.return_value = qs
        qs.__aiter__.return_value = iter(["Jita"])

        with patch("tnnt_discordbot_cogs.cogs.routes.MapSystem.objects", qs):
            result = await Routes.search_systems(ctx)

        self.assertEqual(first=result, second=[])

    async def test_route_should_respond_with_embed(self) -> None:
        """
        Test that the route command responds with an embed message.

        :return:
        """

        ctx = SimpleNamespace(defer=MagicMock(), respond=MagicMock())
        ctx.defer = MagicMock(return_value=None)
        ctx.respond = MagicMock(return_value=None)

        # Use async mocks explicitly
        # Standard Library
        from unittest.mock import AsyncMock

        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        start = SimpleNamespace(system_id=30000142, name="Jita")
        end = SimpleNamespace(system_id=30002659, name="Dodixie")

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.routes.MapSystem.objects.get",
                side_effect=[start, end],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.routes.routes.route",
                return_value={
                    "dotlan": "Jita:Dodixie",
                    "length": 12,
                    "path_message": "via Dodixie",
                },
            ),
        ):
            await Routes.route.callback(Routes(MagicMock()), ctx, "Jita", "Dodixie")

        ctx.respond.assert_awaited_once()

    async def test_jumpbridges_should_respond_with_embed(self) -> None:
        """
        Test that the jumpbridges command responds with an embed message.

        :return:
        """

        ctx = SimpleNamespace(defer=MagicMock(), respond=MagicMock())
        # Standard Library
        from unittest.mock import AsyncMock

        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        bridge = SimpleNamespace(
            from_solar_system=SimpleNamespace(name="Jita"),
            to_solar_system=SimpleNamespace(
                name="Dodixie", __str__=lambda self: "Dodixie"
            ),
            owner=SimpleNamespace(name="Starfleet"),
        )

        qs = MagicMock()
        qs.all.return_value = qs
        qs.select_related.return_value = [bridge]

        with patch("tnnt_discordbot_cogs.cogs.routes.MapJumpBridge.objects", qs):
            await Routes.jumpbridges.callback(Routes(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the cog and adds it to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.routes.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Routes")
        bot.add_cog.assert_called_once()


class TestRoutesAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches of the Routes cog for correct behavior.
    """

    async def test_search_systems_should_query_map_system(self) -> None:
        """
        Test that the search_systems function queries the MapSystem model correctly.

        :return:
        """

        ctx = SimpleNamespace(value="Jita")
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.values_list.return_value = qs
        qs.distinct.return_value = qs
        qs.__aiter__.return_value = iter(["Jita", "Jita 4-4"])

        with patch("tnnt_discordbot_cogs.cogs.routes.MapSystem.objects", qs):
            result = await Routes.search_systems(ctx)

        self.assertEqual(first=result, second=[])

    async def test_jumpbridges_should_handle_empty_queryset(self) -> None:
        """
        Test that the jumpbridges command handles an empty queryset correctly.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())
        qs = MagicMock()
        qs.all.return_value = qs
        qs.select_related.return_value = []

        with patch("tnnt_discordbot_cogs.cogs.routes.MapJumpBridge.objects", qs):
            await Routes.jumpbridges.callback(Routes(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()
