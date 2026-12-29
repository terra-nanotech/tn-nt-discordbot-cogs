"""
Tests for the WhereIs cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.where_is import WhereIs, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestWhereIs(NoSocketsTestCase):
    """
    Test the WhereIs cog for correct behavior.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the WhereIs cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(WhereIs(bot).bot, bot)

    def test_pluralize_should_handle_common_endings(self) -> None:
        """
        Test that the pluralize method correctly handles common word endings.

        :return:
        """

        self.assertEqual(first=WhereIs.pluralize("ship"), second="ships")
        self.assertEqual(first=WhereIs.pluralize("box"), second="boxes")
        self.assertEqual(first=WhereIs.pluralize("battery"), second="batteries")
        self.assertEqual(first=WhereIs.pluralize(""), second="")

    async def test_slash_where_is_should_report_missing_items(self) -> None:
        """
        Test that the slash_where_is command reports missing items correctly.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(return_value=False)

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user",
                return_value=SimpleNamespace(
                    character_ownerships=SimpleNamespace(
                        all=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(return_value=[])
                            )
                        )
                    )
                ),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()

    async def test_slash_where_is_should_handle_missing_discord_link(self) -> None:
        """
        Test that the slash_where_is command handles the case when the Discord user is not linked.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        # Alliance Auth
        from allianceauth.services.modules.discord.models import DiscordUser

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user",
                side_effect=DiscordUser.DoesNotExist,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()

    def test_setup_should_unload_both_names_and_add_cog(self) -> None:
        """
        Test that the setup function unloads both names of the WhereIs cog and adds it to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.where_is.unload_cog") as unload:
            setup(bot)

        self.assertEqual(first=unload.call_count, second=2)
        bot.add_cog.assert_called_once()

    async def test_search_items_should_return_matching_names(self) -> None:
        """
        Test that the search_items method returns matching item names based on the query.

        :return:
        """

        class AsyncNames:
            """
            Async iterator that yields item names matching the query.
            """

            def __init__(self, names):
                """
                Initialize the async iterator with a list of names.

                :param names:
                """

                self.names = iter(names)

            def filter(self, *args, **kwargs):
                """
                Filter the names based on the provided arguments.

                :param args:
                :param kwargs:
                :return:
                """

                return self

            def order_by(self, *args, **kwargs):
                """
                Order the names based on the provided arguments.

                :param args:
                :param kwargs:
                :return:
                """

                return self

            def values_list(self, *args, **kwargs):
                """
                Return the list of names as a values list.

                :param args:
                :param kwargs:
                :return:
                """

                return self

            def distinct(self):
                """
                Return distinct names.

                :return:
                """

                return self

            def __getitem__(self, key):
                """
                Get the item at the specified key.

                :param key:
                :return:
                """

                return self

            def __aiter__(self):
                """
                Return the async iterator itself.

                :return:
                """

                return self

            async def __anext__(self):
                """
                Return the next item from the async iterator.

                :return:
                """

                try:
                    return next(self.names)
                except StopIteration:
                    raise StopAsyncIteration

        ctx = SimpleNamespace(value="Rif")
        qs = AsyncNames(["Rifter"])

        with patch("tnnt_discordbot_cogs.cogs.where_is.EveItemType.objects", qs):
            result = await WhereIs.search_items(ctx)

        self.assertEqual(first=result, second=["Rifter"])

    async def test_search_systems_should_return_matching_names(self) -> None:
        """
        Test that search_systems returns matching system names.

        :return:
        """

        class AsyncNames:
            """
            Async iterator class to simulate querysets returning system names.
            """

            def __init__(self, names):
                """
                Initialize the async iterator with the given names.

                :param names:
                """

                self.names = iter(names)

            def filter(self, *args, **kwargs):
                """
                Simulate filtering the queryset.

                :param args:
                :param kwargs:
                :return:
                """

                return self

            def values_list(self, *args, **kwargs):
                """
                Simulate retrieving a list of values from the queryset.

                :param args:
                :param kwargs:
                :return:
                """

                return self

            def distinct(self):
                """
                Simulate retrieving distinct values from the queryset.

                :return:
                """

                return self

            def __getitem__(self, key):
                """
                Simulate retrieving an item from the queryset.

                :param key:
                :return:
                """

                return self

            def __aiter__(self):
                """
                Return the async iterator itself.

                :return:
                """

                return self

            async def __anext__(self):
                """
                Return the next item from the async iterator.

                :return:
                """

                try:
                    return next(self.names)
                except StopIteration:
                    raise StopAsyncIteration

        ctx = SimpleNamespace(value="Jita")
        qs = AsyncNames(["Jita"])

        with patch("tnnt_discordbot_cogs.cogs.where_is.MapSystem.objects", qs):
            result = await WhereIs.search_systems(ctx)

        self.assertEqual(first=result, second=["Jita"])

    async def test_slash_where_is_should_format_found_asset(self) -> None:
        """
        Test that the slash_where_is command formats a found asset correctly.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=[1001])
                    )
                )
            )
        )
        asset = SimpleNamespace(
            character=SimpleNamespace(
                character=SimpleNamespace(character_name="Jean Luc Picard")
            ),
            location_name=SimpleNamespace(location_name="Jita IV - Moon 4"),
        )
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(return_value=True)
        qs.__aiter__.return_value = iter([asset])

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user", return_value=user
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", "Jita"
            )

        ctx.respond.assert_awaited_once()

    async def test_slash_where_is_should_format_plural_assets(self) -> None:
        """
        Test that the slash_where_is command formats multiple found assets correctly.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=[1001])
                    )
                )
            )
        )

        asset1 = SimpleNamespace(
            character=SimpleNamespace(
                character=SimpleNamespace(character_name="Jean Luc Picard")
            ),
            location_name=SimpleNamespace(location_name="Jita"),
        )
        asset2 = SimpleNamespace(
            character=SimpleNamespace(
                character=SimpleNamespace(character_name="William Riker")
            ),
            location_name=SimpleNamespace(location_name="Amarr"),
        )
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(return_value=True)
        qs.__aiter__.return_value = iter([asset1, asset2])

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user", return_value=user
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", "Jita"
            )

        ctx.respond.assert_awaited_once()

    async def test_slash_where_is_should_handle_asset_lookup_exception(self) -> None:
        """
        Test that the slash_where_is command handles exceptions during asset lookup.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=[1001])
                    )
                )
            )
        )
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(side_effect=RuntimeError("boom"))

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user", return_value=user
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()

    async def test_slash_where_is_should_handle_plural_item_and_existing_character(
        self,
    ) -> None:
        """
        Test that the slash_where_is command handles plural items and existing characters.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=[1001])
                    )
                )
            )
        )
        asset1 = SimpleNamespace(
            character=SimpleNamespace(
                character=SimpleNamespace(character_name="Jean Luc Picard")
            ),
            location_name=SimpleNamespace(location_name="Jita"),
        )
        asset2 = SimpleNamespace(
            character=SimpleNamespace(
                character=SimpleNamespace(character_name="Jean Luc Picard")
            ),
            location_name=SimpleNamespace(location_name="Jita"),
        )
        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(return_value=True)
        qs.__aiter__.return_value = iter([asset1, asset2])

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user", return_value=user
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifters", None
            )

        ctx.respond.assert_awaited_once()


class TestWhereIsAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches of the WhereIs cog, including missing items,
    missing Discord link, and missing permissions.
    """

    async def test_slash_where_is_should_report_missing_items(self) -> None:
        """
        Test that the slash_where_is command reports missing items.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.aexists = AsyncMock(return_value=False)

        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=[1001])
                    )
                )
            )
        )

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user", return_value=user
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.CharacterAsset.objects.filter",
                return_value=qs,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()

    async def test_slash_where_is_should_handle_missing_discord_link(self) -> None:
        """
        Test that the slash_where_is command handles a missing Discord link.

        :return:
        """

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        # Alliance Auth
        from allianceauth.services.modules.discord.models import DiscordUser

        with (
            patch("tnnt_discordbot_cogs.cogs.where_is.has_any_perm", return_value=True),
            patch(
                "tnnt_discordbot_cogs.cogs.where_is.get_auth_user",
                side_effect=DiscordUser.DoesNotExist,
            ),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()

    async def test_slash_where_is_should_handle_missing_permissions(self) -> None:
        """
        Test that the slash_where_is command handles missing permissions.

        :return:
        """

        # Third Party
        from discord.ext import commands

        ctx = SimpleNamespace(
            author=SimpleNamespace(id=1001),
            guild=SimpleNamespace(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.where_is.has_any_perm",
            side_effect=commands.MissingPermissions(["corptools.view_characteraudit"]),
        ):
            await WhereIs.slash_where_is.callback(
                WhereIs(MagicMock()), ctx, "Rifter", None
            )

        ctx.respond.assert_awaited()
