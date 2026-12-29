"""
Tests for the PriceCheck cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Third Party
from discord import Embed

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.price_check import (
    MarketRegion,
    MarketSystem,
    PriceCheck,
    setup,
)
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestPriceCheck(NoSocketsTestCase):
    """
    Tests for the PriceCheck cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the PriceCheck cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()
        self.assertIs(PriceCheck(bot).bot, bot)

    def test_should_expose_market_enums(self) -> None:
        """
        Test that the market enums are exposed correctly.

        :return:
        """

        self.assertEqual(first=MarketRegion.PLEXMARKET.value, second=19000001)
        self.assertEqual(first=MarketSystem.JITA.value, second=30000142)

    def test_get_plex_market_should_return_region(self) -> None:
        """
        Test that the _get_plex_market method returns the correct region.

        :return:
        """

        markets = PriceCheck._get_plex_market()
        self.assertEqual(first=markets[0]["region_id"], second=19000001)

    def test_get_market_data_should_return_json(self) -> None:
        """
        Test that the _get_market_data method returns the correct JSON data.

        :return:
        """

        with patch("tnnt_discordbot_cogs.cogs.price_check.requests.get") as request:
            request.return_value.raise_for_status.return_value = None
            request.return_value.json.return_value = {
                "587": {"sell": {"min": 100}, "buy": {"max": 90}}
            }

            result = PriceCheck._get_market_data(
                {"name": "Jita", "system_id": 30000142}, "587"
            )

        self.assertEqual(first=result["587"]["sell"]["min"], second=100)

    def test_get_market_data_should_return_none_on_request_error(self) -> None:
        """
        Test that the _get_market_data method returns None on request error.

        :return:
        """

        # Third Party
        import requests

        with patch(
            "tnnt_discordbot_cogs.cogs.price_check.requests.get",
            side_effect=requests.RequestException("boom"),
        ):
            result = PriceCheck._get_market_data(
                {"name": "Jita", "system_id": 30000142}, "587"
            )

        self.assertIsNone(result)

    def test_get_market_data_should_use_region_for_plex(self) -> None:
        """
        Test that the _get_market_data method uses the region for PLEX.

        :return:
        """

        with patch("tnnt_discordbot_cogs.cogs.price_check.requests.get") as request:
            request.return_value.raise_for_status.return_value = None
            request.return_value.json.return_value = {"44992": {}}

            result = PriceCheck._get_market_data(
                {"name": "PLEX", "region_id": 19000001}, "44992"
            )

        self.assertIn(member="44992", container=result)

    def test_build_market_price_embed_should_add_fields(self) -> None:
        """
        Test that the _build_market_price_embed method adds fields to the embed.

        :return:
        """

        embed = Embed(title="Price")

        with (
            patch.object(
                PriceCheck,
                "_get_market_data",
                return_value={
                    "587": {
                        "sell": {"min": 100, "orderCount": 1},
                        "buy": {"max": 90, "orderCount": 0},
                    }
                },
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.locale.setlocale",
                return_value="C",
            ),
        ):
            PriceCheck._build_market_price_embed(
                embed, {"name": "Jita"}, "Rifter", "587"
            )

        self.assertGreater(a=len(embed.fields), b=2)

    def test_build_market_price_embed_should_format_zero_orders(self) -> None:
        """
        Test that the _build_market_price_embed method formats zero orders correctly.

        :return:
        """

        embed = Embed(title="Price")

        with (
            patch.object(
                PriceCheck,
                "_get_market_data",
                return_value={
                    "587": {
                        "sell": {"min": 100, "orderCount": 0},
                        "buy": {"max": 90, "orderCount": 0},
                    }
                },
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.locale.setlocale",
                return_value="C",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.locale.format_string",
                return_value="100.00",
            ),
        ):
            PriceCheck._build_market_price_embed(
                embed, {"name": "Jita"}, "Rifter", "587"
            )

        self.assertTrue(any(field.name.startswith("Sell") for field in embed.fields))

    def test_build_market_price_embed_should_format_single_orders(self) -> None:
        """
        Test that the _build_market_price_embed method formats single orders correctly.

        :return:
        """

        embed = Embed(title="Price")

        with (
            patch.object(
                PriceCheck,
                "_get_market_data",
                return_value={
                    "587": {
                        "sell": {"min": 100, "orderCount": 1},
                        "buy": {"max": 90, "orderCount": 1},
                    }
                },
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.locale.setlocale",
                return_value="C",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.locale.format_string",
                return_value="100.00",
            ),
        ):
            PriceCheck._build_market_price_embed(
                embed, {"name": "Jita"}, "Rifter", "587"
            )

        self.assertTrue(any(field.name.startswith("Buy") for field in embed.fields))

    def test_build_market_price_embed_should_add_api_error(self) -> None:
        """
        Test that the _build_market_price_embed method adds an API error field when market data is None.

        :return:
        """

        embed = Embed(title="Price")

        with patch.object(PriceCheck, "_get_market_data", return_value=None):
            PriceCheck._build_market_price_embed(
                embed, {"name": "Jita"}, "Rifter", "587"
            )

        self.assertTrue(any(field.name == "API Error" for field in embed.fields))

    def test_price_check_should_report_missing_item_name(self) -> None:
        """
        Test that the _price_check method reports an error when the item name is missing.

        :return:
        """

        embed = PriceCheck._price_check(markets=[], item_name=None)
        self.assertTrue(any(field.name == "Error" for field in embed.fields))

    def test_price_check_should_report_unknown_item(self) -> None:
        """
        Test that the _price_check method reports an error when the item is unknown.

        :return:
        """

        qs = MagicMock()
        qs.filter.return_value.values_list.return_value.__getitem__.side_effect = (
            IndexError
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.price_check.ItemType.objects.filter",
            return_value=qs.filter.return_value,
        ):
            embed = PriceCheck._price_check(
                markets=[{"name": "Jita", "system_id": 30000142}], item_name="Unknown"
            )

        self.assertTrue(any(field.name == "Error" for field in embed.fields))

    async def test_search_item_should_handle_empty_and_matching_query(self) -> None:
        """
        Test that the _search_item method handles both empty and matching queries correctly.

        :return:
        """

        empty = await PriceCheck._search_item(SimpleNamespace(value=""))

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.values_list.return_value = qs
        qs.__getitem__.return_value = ["Rifter"]

        with patch("tnnt_discordbot_cogs.cogs.price_check.ItemType.objects", qs):
            result = await PriceCheck._search_item(SimpleNamespace(value="Rif"))

        self.assertEqual(first=empty, second=[])
        self.assertEqual(first=result, second=["Rifter"])

    async def test_market_commands_should_respond(self) -> None:
        """
        Test that the market command callbacks respond correctly.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        with patch.object(
            PriceCheck, "_price_check", return_value=MagicMock()
        ) as price:
            await PriceCheck.jita.callback(PriceCheck(MagicMock()), ctx, "Rifter")
            await PriceCheck.amarr.callback(PriceCheck(MagicMock()), ctx, "Rifter")
            await PriceCheck.rens.callback(PriceCheck(MagicMock()), ctx, "Rifter")
            await PriceCheck.hek.callback(PriceCheck(MagicMock()), ctx, "Rifter")
            await PriceCheck.dodixie.callback(PriceCheck(MagicMock()), ctx, "Rifter")
            await PriceCheck.all_markets.callback(
                PriceCheck(MagicMock()), ctx, "Rifter"
            )

        self.assertEqual(first=ctx.respond.await_count, second=6)
        self.assertEqual(first=price.call_count, second=6)

    async def test_plex_should_use_plex_market(self) -> None:
        """
        Test that the plex command uses the PLEX market.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        with patch.object(
            PriceCheck, "_price_check", return_value=MagicMock()
        ) as price:
            await PriceCheck.plex.callback(PriceCheck(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()
        self.assertEqual(first=price.call_args.kwargs["item_name"], second="PLEX")

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing cog and adds a new one.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.price_check.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="PriceCheck")
        bot.add_cog.assert_called_once()

    def test_price_check_should_build_known_item_and_plex_embeds(self) -> None:
        """
        Test that the _price_check method builds embeds for known items and PLEX.

        :return:
        """

        qs = MagicMock()
        qs.filter.return_value.values_list.return_value.__getitem__.return_value = [587]

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.price_check.ItemType.objects.filter",
                return_value=qs.filter.return_value,
            ),
            patch.object(PriceCheck, "_build_market_price_embed"),
        ):
            known = PriceCheck._price_check(
                [{"name": "Jita", "system_id": 30000142}], "Rifter"
            )
            plex = PriceCheck._price_check([], "PLEX")

        self.assertEqual(first=known.title, second="Price Lookup: Rifter")
        self.assertEqual(first=plex.title, second="Price Lookup: PLEX")
