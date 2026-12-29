"""
Market Price Checks cog for discordbot - https://github.com/pvyParts/allianceauth-discordbot
"""

# pylint: disable=too-many-locals

# Standard Library
import locale
from enum import Enum

# Third Party
import requests
from discord import AutocompleteContext, Color, Embed, SlashCommandGroup, option
from discord.ext import commands
from eve_sde.models import ItemType

# Alliance Auth
from allianceauth.eveonline.evelinks import eveimageserver
from allianceauth.services.hooks import get_extension_logger

# Alliance Auth Discord Bot
from aadiscordbot import app_settings

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs import __user_agent__
from tnnt_discordbot_cogs.helper import unload_cog
from tnnt_discordbot_cogs.providers.applogger import AppLogger

logger = AppLogger(my_logger=get_extension_logger(name=__name__))


class MarketRegion(Enum):
    """
    Market Region Enum
    """

    PLEXMARKET = 19000001


class MarketSystem(Enum):
    """
    Market System Enum
    """

    JITA = 30000142
    AMARR = 60008494
    RENS = 60004588
    HEK = 60005686
    DODIXIE = 30002659


class PriceCheck(commands.Cog):
    """
    Price checks on Jita, Amarr, Rens, Hek and Dodixie markets
    """

    price_commands = SlashCommandGroup(
        "price", "Price Checks", guild_ids=app_settings.get_all_servers()
    )

    def __init__(self, bot):
        """
        Initialize the PriceCheck cog

        :param bot: The bot instance
        :type bot: commands.Bot
        """

        self.bot = bot

    @staticmethod
    def _get_plex_market():
        """
        Get the PLEX market data

        :return: The PLEX market data
        :rtype: list[dict]
        """

        return [
            {"name": "Global PLEX Market", "region_id": MarketRegion.PLEXMARKET.value}
        ]

    @staticmethod
    def _get_market_data(market: dict, eve_type_id: str) -> dict | None:
        """
        Get the market data for a specific system and item type
        This method fetches market data from the Fuzzwork API.
        The Fuzzwork API provides aggregated market data for EVE Online.
        https://market.fuzzwork.co.uk/aggregates/

        :param market: The market dictionary containing system ID and name
        :type market: dict
        :param eve_type_id: The EVE type ID of the item to fetch data for
        :type eve_type_id: str
        :return: Market data as a json or None if the request fails
        :rtype: Optional[dict]
        """

        market_system_id = market.get("system_id", None)
        market_region_id = market.get("region_id", None)

        url = "https://market.fuzzwork.co.uk/aggregates/"

        url_params = {
            "region" if market_region_id else "system": market_region_id
            or market_system_id,
            "types": eve_type_id,
        }

        request_headers = {"User-Agent": __user_agent__}

        try:
            response = requests.get(
                url=url, params=url_params, headers=request_headers, timeout=5.00
            )
            response.raise_for_status()

            return response.json()
        except requests.RequestException as e:
            logger.error(f"Failed to fetch market data: {e}")

            return None

    @classmethod
    def _build_market_price_embed(
        cls, embed: Embed, market: dict, item_name: str, eve_type_id: str
    ) -> None:
        """
        Build the price embed for the selected market

        :param embed: The embed object to add market price information to
        :type embed: discord.Embed
        :param market: The market dictionary containing system ID and name
        :type market: dict
        :param item_name: The name of the item
        :type item_name: str
        :param eve_type_id: The EVE type ID of the item
        :type eve_type_id: str
        :return: None
        :rtype: None
        """

        market_name = market["name"]
        market_data = cls._get_market_data(market=market, eve_type_id=eve_type_id)

        embed.add_field(
            name=f"{market_name}",
            value=f"Prices for {item_name} on the {market_name}.",
            inline=False,
        )

        if market_data:
            sell_min = market_data[eve_type_id]["sell"]["min"]
            sell_order_count = int(market_data[eve_type_id]["sell"]["orderCount"])
            buy_max = market_data[eve_type_id]["buy"]["max"]
            buy_order_count = int(market_data[eve_type_id]["buy"]["orderCount"])
            thumbnail_url = eveimageserver.type_icon_url(
                type_id=int(eve_type_id), size=64
            )

            # Set the Embed thumbnail
            embed.set_thumbnail(url=thumbnail_url)

            locale.setlocale(category=locale.LC_ALL, locale="")

            # Sell order price
            market_min_sell_order_price = locale.format_string(
                f="%.2f", val=float(sell_min), grouping=True
            )

            sell_orders_string = f"{sell_order_count} Orders"
            if sell_order_count == 0:
                market_min_sell_order_price = "No sell orders found"
                sell_orders_string = "No Orders"

            if 0 < sell_order_count < 2:
                sell_orders_string = f"{sell_order_count} Order"

            embed.add_field(
                name=f"Sell Order Price ({sell_orders_string})",
                value=f"{market_min_sell_order_price} ISK",
                inline=True,
            )

            # Buy order price
            market_max_buy_order_price = locale.format_string(
                f="%.2f", val=float(buy_max), grouping=True
            )

            buy_orders_string = f"{buy_order_count} Orders"
            if buy_order_count == 0:
                market_max_buy_order_price = "No buy orders found"
                buy_orders_string = "No Orders"

            if 0 < buy_order_count < 2:
                buy_orders_string = f"{buy_order_count} Order"

            embed.add_field(
                name=f"Buy Order Price ({buy_orders_string})",
                value=f"{market_max_buy_order_price} ISK",
                inline=True,
            )
        else:
            embed.add_field(
                name="API Error",
                value=f"Could not not fetch the price for the {market_name} market.",
                inline=False,
            )

    @staticmethod
    async def _search_item(ctx: AutocompleteContext) -> list:
        """
        Autocomplete function for item name input

        :param ctx: The autocomplete context
        :type ctx: AutocompleteContext
        :return: A list of item names matching the query
        :rtype: list[str]
        """

        query = ctx.value.strip()

        if not query:
            return []

        return list(
            ItemType.objects.filter(
                name__icontains=query, published=1, market_group__isnull=False
            ).values_list("name", flat=True)[:10]
        )

    @classmethod
    def _price_check(cls, markets, item_name: str = None) -> Embed:
        """
        Check the price of an item on the specified markets

        :param markets: A list of market dictionaries to check prices in
        :type markets: list[dict]
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The embed containing the price information
        :rtype: discord.Embed
        """

        if item_name:
            # Special case: PLEX market
            if item_name.lower() == "plex":
                item_name = "PLEX"
                markets = cls._get_plex_market()

            try:
                eve_type_id = str(
                    ItemType.objects.filter(name__iexact=item_name).values_list(
                        "id", flat=True
                    )[0]
                )
            except (ItemType.DoesNotExist, IndexError):
                embed = Embed(
                    title=f"Price Lookup for {item_name}",
                    color=Color.orange(),
                )

                embed.add_field(
                    name="Error",
                    value=(
                        f"{item_name} could not be found. "
                        "Are you sure you spelled it correctly?"
                    ),
                    inline=False,
                )
            else:
                embed = Embed(
                    title=f"Price Lookup: {item_name}",
                    color=Color.green(),
                )

                for market in markets:
                    cls._build_market_price_embed(
                        embed=embed,
                        market=market,
                        item_name=item_name,
                        eve_type_id=eve_type_id,
                    )
        else:
            embed = Embed(
                title="Price Lookup",
                color=Color.red(),
            )

            embed.add_field(
                name="Error",
                value=(
                    "You forget to enter an item you want to lookup the price for ..."
                ),
                inline=False,
            )

        return embed

    @price_commands.command(
        name="all_markets",
        description="Check an item price on all major market hubs",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def all_markets(self, ctx, item_name: str):
        """
        Check an item price on all major market hubs

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[
                    {"name": "Jita Market", "system_id": MarketSystem.JITA.value},
                    {"name": "Amarr Market", "system_id": MarketSystem.AMARR.value},
                    {"name": "Rens Market", "system_id": MarketSystem.RENS.value},
                    {"name": "Hek Market", "system_id": MarketSystem.HEK.value},
                    {"name": "Dodixie Market", "system_id": MarketSystem.DODIXIE.value},
                ],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="jita",
        description="Check an item price on Jita market",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def jita(self, ctx, item_name: str):
        """
        Check an item price on Jita market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[{"name": "Jita Market", "system_id": MarketSystem.JITA.value}],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="amarr",
        description="Check an item price on Amarr market",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def amarr(self, ctx, item_name: str):
        """
        Check an item price on Amarr market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[
                    {"name": "Amarr Market", "system_id": MarketSystem.AMARR.value}
                ],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="rens",
        description="Check an item price on Rens market",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def rens(self, ctx, item_name: str):
        """
        Check an item price on Rens market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[{"name": "Rens Market", "system_id": MarketSystem.RENS.value}],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="hek",
        description="Check an item price on Hek market",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def hek(self, ctx, item_name: str):
        """
        Check an item price on Hek market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[{"name": "Hek Market", "system_id": MarketSystem.HEK.value}],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="dodixie",
        description="Check an item price on Dodixie market",
    )
    @option(
        name="item_name", description="Search for an item…", autocomplete=_search_item
    )
    async def dodixie(self, ctx, item_name: str):
        """
        Check an item price on Dodixie market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :param item_name: The name of the item to check prices for
        :type item_name: str
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[
                    {"name": "Dodixie Market", "system_id": MarketSystem.DODIXIE.value}
                ],
                item_name=item_name,
            ),
            ephemeral=True,
        )

    @price_commands.command(
        name="plex",
        description="Check the PLEX price on the global PLEX market",
    )
    async def plex(self, ctx):
        """
        Check the PLEX price on the global PLEX market

        :param ctx: The context of the command
        :type ctx: commands.Context
        :return: The response containing the price information
        :rtype: discord.InteractionResponse
        """

        return await ctx.respond(
            embed=self._price_check(
                markets=[],  # PLEX market is a special case, so keep it empty, it will be set later in the method
                item_name="PLEX",
            ),
            ephemeral=True,
        )


def setup(bot) -> None:
    """
    Set up the cog

    :param bot: The bot instance
    :type bot: commands.Bot
    :return: None
    :rtype: None
    """

    # Unload the PriceCheck cog from `aadiscordbot`, so we can load our own.
    unload_cog(bot=bot, cog_name="PriceCheck")

    # Add the PriceCheck cog to the bot
    bot.add_cog(PriceCheck(bot))
