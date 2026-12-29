"""
Tests for the Lookup cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.lookup import Lookup, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestLookup(NoSocketsTestCase):
    """
    Tests for the Lookup cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Lookup cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Lookup(bot).bot, bot)

    def test_get_lookup_channels_should_return_ids(self) -> None:
        """
        Test that the _get_lookup_channels method returns the correct channel IDs.

        :return:
        """

        qs = SimpleNamespace(
            all=MagicMock(
                return_value=[
                    SimpleNamespace(channel=123),
                    SimpleNamespace(channel=456),
                ]
            )
        )

        setting = SimpleNamespace(lookup_channels=qs)
        with patch(
            "tnnt_discordbot_cogs.cogs.lookup.Setting.objects.filter",
            return_value=SimpleNamespace(first=MagicMock(return_value=setting)),
        ):
            result = Lookup._get_lookup_channels()

        self.assertEqual(first=result, second=[123, 456])

    def test_get_lookup_channels_should_return_empty_list(self) -> None:
        """
        Test that the _get_lookup_channels method returns an empty list when no channels are configured.

        :return:
        """

        qs = SimpleNamespace(all=MagicMock(return_value=[]))

        setting = SimpleNamespace(lookup_channels=qs)
        with patch(
            "tnnt_discordbot_cogs.cogs.lookup.Setting.objects.filter",
            return_value=SimpleNamespace(first=MagicMock(return_value=setting)),
        ):
            result = Lookup._get_lookup_channels()

        self.assertEqual(first=result, second=[])

    @patch("tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get")
    def test_get_lookup_embed_should_report_missing_character(self, mock_get) -> None:
        """
        Test that the get_lookup_embed method reports a missing character.

        :return:
        """

        mock_get.side_effect = (
            Lookup.__module__
            and __import__(
                "tnnt_discordbot_cogs.cogs.lookup", fromlist=["EveCharacter"]
            ).EveCharacter.DoesNotExist
        )

        embed = Lookup.get_lookup_embed("Missing")

        self.assertIn(member="does not exist", container=embed.description)

    def test_build_corporation_embeds_should_return_none_without_chars(self) -> None:
        """
        Test that the build_corporation_embeds method returns None when there are no characters in the corporation.

        :return:
        """

        qs = MagicMock()
        qs.count.return_value = 0

        with patch(
            "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
            return_value=qs,
        ):
            result = Lookup.build_corporation_embeds("Starfleet")

        self.assertIsNone(result)

    async def test_slash_lookup_character_should_defer_and_respond(self) -> None:
        """
        Test that the slash_lookup_character command defers and responds correctly.

        :return:
        """

        ctx = MagicMock()
        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        with patch.object(
            Lookup, "get_lookup_embed", return_value=MagicMock()
        ) as embed:
            await Lookup.slash_lookup_character.callback(
                Lookup(MagicMock()), ctx, "Jean Luc Picard", False
            )

        ctx.defer.assert_awaited_once()
        ctx.respond.assert_awaited_once()
        embed.assert_called_once_with("Jean Luc Picard")

    async def test_slash_lookup_corporation_should_report_no_members(self) -> None:
        """
        Test that the slash_lookup_corporation command reports no members when the corporation has none.

        :return:
        """

        ctx = MagicMock()
        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        with patch.object(Lookup, "build_corporation_embeds", return_value=[]):
            await Lookup.slash_lookup_corporation.callback(
                Lookup(MagicMock()), ctx, "Starfleet"
            )

        ctx.respond.assert_awaited_once_with("No Members Found!", ephemeral=True)

    async def test_slash_lookup_character_should_reject_disallowed_channel(
        self,
    ) -> None:
        """
        Test that the slash_lookup_character command rejects execution in a disallowed channel.

        :return:
        """

        ctx = MagicMock()
        ctx.channel = SimpleNamespace(id=999)
        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        with patch.object(Lookup, "_get_lookup_channels", return_value=[123]):
            await Lookup.slash_lookup_character.callback(
                Lookup(MagicMock()), ctx, "Jean Luc Picard", False
            )

        ctx.respond.assert_awaited_once_with(
            "This command is not available in this channel.", ephemeral=True
        )

    async def test_slash_lookup_corporation_should_reject_disallowed_channel(
        self,
    ) -> None:
        """
        Test that the slash_lookup_corporation command rejects execution in a disallowed channel.

        :return:
        """

        ctx = MagicMock()
        ctx.channel = SimpleNamespace(id=999)
        ctx.defer = AsyncMock()
        ctx.respond = AsyncMock()

        with patch.object(Lookup, "_get_lookup_channels", return_value=[123]):
            await Lookup.slash_lookup_corporation.callback(
                Lookup(MagicMock()), ctx, "Starfleet"
            )

        ctx.respond.assert_awaited_once_with(
            "This command is not available in this channel.", ephemeral=True
        )

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing cog and adds the new cog.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.lookup.unload_cog") as unload:
            setup(bot)

        self.assertGreaterEqual(a=unload.call_count, b=2)
        bot.add_cog.assert_called_once()


class TestLookupAdditionalBranches(NoSocketsTestCase):
    """
    Tests for additional branches of the Lookup cog.
    """

    def test_get_csv_should_write_known_alts(self) -> None:
        """
        Test that the get_csv method writes known alternate characters to the CSV file.

        :return:
        """

        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    character_ownerships=SimpleNamespace(
                        all=MagicMock(
                            return_value=SimpleNamespace(
                                select_related=MagicMock(
                                    return_value=[
                                        SimpleNamespace(
                                            character=SimpleNamespace(
                                                character_id=1001,
                                                character_name="Jean Luc Picard",
                                                corporation_id=2001,
                                                corporation_name="Starfleet",
                                                alliance_id=3001,
                                                alliance_name="UFP",
                                            )
                                        )
                                    ]
                                )
                            )
                        )
                    )
                )
            )
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
            return_value=char,
        ):
            csv_file = Lookup.get_csv("Jean Luc Picard")

        self.assertEqual(
            first=csv_file.filename, second="jean-luc-picard-known-alts.csv"
        )

    def test_get_unlinked_lookup_embed_should_add_fields(self) -> None:
        """
        Test that the _get_unlinked_lookup_embed method adds fields for unlinked characters.

        :return:
        """

        char = SimpleNamespace(
            ownership_records=SimpleNamespace(
                values=MagicMock(return_value=[{"user": 1}])
            ),
            __str__=lambda self: "Wesley Crusher",
        )

        user = SimpleNamespace(username="Wesley Crusher")
        linked_character = SimpleNamespace(
            character_name="Wesley Crusher",
            character_id=1001,
            corporation_id=2001,
            corporation_ticker="SFC",
        )

        characters_qs = MagicMock()
        characters_qs.distinct.return_value = [linked_character]

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.User.objects.filter",
                return_value=[user],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=characters_qs,
            ),
        ):
            embed = Lookup._get_unlinked_lookup_embed(char)

        self.assertGreater(a=len(embed.fields), b=0)

    def test_build_corporation_embeds_should_return_header_and_detail(self) -> None:
        """
        Test that the build_corporation_embeds method returns embeds with header and detail information.

        :return:
        """

        char = SimpleNamespace(
            corporation_id=2001,
            alliance_id=3001,
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    profile=SimpleNamespace(
                        main_character=SimpleNamespace(
                            character_id=1001,
                            character_name="Jean Luc Picard",
                            corporation_ticker="SFC",
                            corporation_id=2001,
                        )
                    )
                )
            ),
        )
        chars = MagicMock()
        chars.count.return_value = 1
        chars.__iter__.return_value = iter([char])

        corp_info = SimpleNamespace(ticker="SFC", members=1)

        provider = SimpleNamespace(get_corporation=MagicMock(return_value=corp_info))

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=chars,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCorporationInfo",
                SimpleNamespace(provider=provider),
            ),
            patch.object(
                settings,
                "DISCORD_BOT_MEMBER_ALLIANCES",
                [3001],
                create=True,
            ),
        ):
            embeds = Lookup.build_corporation_embeds("Starfleet")

        self.assertIsNotNone(embeds)

    def test_get_lookup_embed_should_build_linked_character_details(self) -> None:
        """
        Test that the get_lookup_embed method builds the embed with linked character details.

        :return:
        """

        main = SimpleNamespace(
            corporation_ticker="SFC",
            character_id=1001,
        )
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main,
                state=SimpleNamespace(name="Member"),
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=["Starfleet"])
                    )
                )
            ),
            discord=SimpleNamespace(uid=1001),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(
                                    return_value=[
                                        (
                                            "Jean Luc Picard",
                                            "SFC",
                                            1001,
                                            2001,
                                        )
                                    ]
                                )
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=False,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertIn(member="linked", container=embed.description)

    def test_get_lookup_embed_should_build_statistics_details(self) -> None:
        """
        Test that the get_lookup_embed method builds the embed with statistics details.

        :return:
        """

        main = SimpleNamespace(corporation_ticker="SFC", character_id=1001)
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main,
                state=SimpleNamespace(name="Member"),
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(values_list=MagicMock(return_value=[]))
                )
            ),
            discord=SimpleNamespace(uid=1001),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(
                                    return_value=[
                                        (
                                            "Jean Luc Picard",
                                            "SFC",
                                            1001,
                                            2001,
                                            10,
                                            5,
                                            20,
                                            4,
                                            100000,
                                            25000,
                                        )
                                    ]
                                )
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=True,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertGreater(a=len(embed.fields), b=0)

    async def test_slash_lookup_character_should_return_csv_file(self) -> None:
        """
        Test that the slash_lookup_character command returns a CSV file when requested.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch.object(
                Lookup, "get_csv", return_value=SimpleNamespace(filename="alts.csv")
            ),
            patch.object(Lookup, "get_lookup_embed", return_value=SimpleNamespace()),
        ):
            await Lookup.slash_lookup_character.callback(
                Lookup(MagicMock()),
                ctx,
                "Jean Luc Picard",
                True,
            )

        ctx.respond.assert_awaited_once()

    async def test_slash_lookup_corporation_should_send_each_embed(self) -> None:
        """
        Test that the slash_lookup_corporation command sends each embed for the corporation.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with patch.object(
            Lookup,
            "build_corporation_embeds",
            return_value=[SimpleNamespace(), SimpleNamespace()],
        ):
            await Lookup.slash_lookup_corporation.callback(
                Lookup(MagicMock()), ctx, "Starfleet"
            )

        self.assertGreaterEqual(a=ctx.respond.await_count, b=2)

    def test_get_unlinked_lookup_embed_should_handle_no_old_users(self) -> None:
        """
        Test that the _get_unlinked_lookup_embed method handles the case where there are no old users.

        :return:
        """

        char = SimpleNamespace(
            ownership_records=SimpleNamespace(values=MagicMock(return_value=[])),
            __str__=lambda self: "Wesley Crusher",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.User.objects.filter", return_value=[]
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=SimpleNamespace(distinct=MagicMock(return_value=[])),
            ),
        ):
            embed = Lookup._get_unlinked_lookup_embed(char)

        self.assertIn(member="No user links found", container=str(embed.fields))

    def test_get_lookup_embed_should_handle_unknown_discord_and_missing_audit(
        self,
    ) -> None:
        """
        Test that the get_lookup_embed method handles unknown Discord users and missing audit statistics.

        :return:
        """

        main = SimpleNamespace(corporation_ticker="SFC", character_id=1001)
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main,
                state=SimpleNamespace(name="Member"),
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(values_list=MagicMock(return_value=[]))
                )
            ),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(
                                    return_value=[
                                        (
                                            "Jean Luc Picard",
                                            "SFC",
                                            1001,
                                            2001,
                                        )
                                    ]
                                )
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=False,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertGreater(a=len(embed.fields), b=0)

    def test_get_lookup_embed_should_return_unlinked_when_profile_missing(self) -> None:
        """
        Test that the get_lookup_embed method returns an unlinked embed when the user's profile is missing.

        :return:
        """

        class UnlinkedProfile:
            """
            Represents a user profile that is not linked to a main character.
            """

            @property
            def main_character(self):
                """
                Get the main character of the profile.

                :return:
                """

                raise ObjectDoesNotExist

        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(profile=UnlinkedProfile())
            ),
            ownership_records=SimpleNamespace(values=MagicMock(return_value=[])),
            __str__=lambda self: "Wesley Crusher",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.User.objects.filter", return_value=[]
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=SimpleNamespace(distinct=MagicMock(return_value=[])),
            ),
        ):
            embed = Lookup.get_lookup_embed("Wesley Crusher")

        self.assertIn(member="unlinked", container=embed.description)

    def test_get_lookup_embed_should_paginate_linked_characters(self) -> None:
        """
        Test that the get_lookup_embed method paginates linked characters correctly.

        :return:
        """

        main = SimpleNamespace(corporation_ticker="SFC", character_id=1001)
        alts = [(f"Character {i}", "SFC", 1001 + i, 2001) for i in range(8)]
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main, state=SimpleNamespace(name="Member")
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=["Starfleet"])
                    )
                )
            ),
            discord=SimpleNamespace(uid=1001),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(return_value=alts)
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=False,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertGreater(a=len(embed.fields), b=2)

    def test_get_unlinked_lookup_embed_should_paginate_found_characters(self) -> None:
        """
        Test that the _get_unlinked_lookup_embed method paginates found characters correctly.

        :return:
        """

        char = SimpleNamespace(
            ownership_records=SimpleNamespace(
                values=MagicMock(return_value=[{"user": 1}])
            ),
            __str__=lambda self: "Wesley Crusher",
        )
        characters = [
            SimpleNamespace(
                character_name=f"Character {i}",
                character_id=1001 + i,
                corporation_id=2001,
                corporation_ticker="SFC",
            )
            for i in range(8)
        ]

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.User.objects.filter",
                return_value=[SimpleNamespace(username="Beverly Crusher")],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=SimpleNamespace(
                    distinct=MagicMock(return_value=characters)
                ),
            ),
        ):
            embed = Lookup._get_unlinked_lookup_embed(char)

        self.assertGreater(a=len(embed.fields), b=1)

    def test_build_corporation_embeds_should_merge_existing_mains(self) -> None:
        """
        Test that the build_corporation_embeds method merges existing main characters correctly.

        :return:
        """

        main = SimpleNamespace(
            character_id=1001,
            character_name="Jean Luc Picard",
            corporation_ticker="SFC",
            corporation_id=2001,
        )
        char1 = SimpleNamespace(
            corporation_id=2001,
            alliance_id=3002,
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(profile=SimpleNamespace(main_character=main))
            ),
        )
        char2 = SimpleNamespace(
            corporation_id=2001,
            alliance_id=3002,
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(profile=SimpleNamespace(main_character=main))
            ),
        )
        chars = MagicMock(
            count=MagicMock(return_value=2),
            __iter__=MagicMock(return_value=iter([char1, char2])),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=chars,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCorporationInfo",
                SimpleNamespace(
                    provider=SimpleNamespace(
                        get_corporation=MagicMock(
                            return_value=SimpleNamespace(ticker="SFC", members=2)
                        )
                    )
                ),
            ),
            patch.object(
                settings,
                "DISCORD_BOT_MEMBER_ALLIANCES",
                [3001],
                create=True,
            ),
        ):
            embeds = Lookup.build_corporation_embeds("Starfleet")

        self.assertGreater(a=len(embeds), b=0)

    def test_get_lookup_embed_should_handle_zero_statistics(self) -> None:
        """
        Test that the get_lookup_embed method handles characters with zero statistics correctly.

        :return:
        """

        main = SimpleNamespace(corporation_ticker="SFC", character_id=1001)
        alts = [("Jean Luc Picard", "SFC", 1001, 2001, 0, 0, 0, 0, 0, 0)]
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main, state=SimpleNamespace(name="Member")
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(values_list=MagicMock(return_value=[]))
                )
            ),
            discord=SimpleNamespace(uid=1001),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(return_value=alts)
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=True,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertGreater(a=len(embed.fields), b=0)

    def test_build_corporation_embeds_should_skip_own_alliance_and_missing_main(
        self,
    ) -> None:
        """
        Test that the build_corporation_embeds method skips characters belonging to the user's own alliance and characters with missing main characters.

        :return:
        """

        own_char = SimpleNamespace(corporation_id=2001, alliance_id=3001)
        missing_main_char = SimpleNamespace(
            corporation_id=2001,
            alliance_id=3002,
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    profile=SimpleNamespace(main_character_property=None)
                )
            ),
        )
        chars = MagicMock(
            count=MagicMock(return_value=2),
            __iter__=MagicMock(return_value=iter([own_char, missing_main_char])),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=chars,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCorporationInfo",
                SimpleNamespace(
                    provider=SimpleNamespace(
                        get_corporation=MagicMock(
                            return_value=SimpleNamespace(ticker="SFC", members=2)
                        )
                    )
                ),
            ),
            patch.object(
                settings,
                "DISCORD_BOT_MEMBER_ALLIANCES",
                [3001],
                create=True,
            ),
        ):
            embeds = Lookup.build_corporation_embeds("Starfleet")

        self.assertGreater(a=len(embeds), b=0)

    def test_build_corporation_embeds_should_paginate_output(self) -> None:
        """
        Test that the build_corporation_embeds method paginates output correctly when there are more than a certain number of characters.

        :return:
        """

        mains = [
            SimpleNamespace(
                character_id=1000 + i,
                character_name=f"Character {i}",
                corporation_ticker="SFC",
                corporation_id=2001,
            )
            for i in range(11)
        ]
        chars = []
        for index, main in enumerate(mains):
            chars.append(
                SimpleNamespace(
                    corporation_id=2001,
                    alliance_id=3002,
                    character_ownership=SimpleNamespace(
                        user=SimpleNamespace(
                            profile=SimpleNamespace(main_character=main)
                        )
                    ),
                )
            )
        chars_qs = MagicMock(
            count=MagicMock(return_value=len(chars)),
            __iter__=MagicMock(return_value=iter(chars)),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=chars_qs,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCorporationInfo",
                SimpleNamespace(
                    provider=SimpleNamespace(
                        get_corporation=MagicMock(
                            return_value=SimpleNamespace(ticker="SFC", members=11)
                        )
                    )
                ),
            ),
            patch.object(
                settings,
                "DISCORD_BOT_MEMBER_ALLIANCES",
                [3001],
                create=True,
            ),
        ):
            embeds = Lookup.build_corporation_embeds("Starfleet")

        self.assertGreater(a=len(embeds), b=2)

    def test_get_lookup_embed_should_paginate_more_than_six_fields(self) -> None:
        """
        Test that the get_lookup_embed method paginates correctly when there are more than six fields.

        :return:
        """

        main = SimpleNamespace(corporation_ticker="SFC", character_id=1001)
        alts = [(f"Character {i}", "SFC", 1001 + i, 2001) for i in range(43)]
        user = SimpleNamespace(
            profile=SimpleNamespace(
                main_character=main, state=SimpleNamespace(name="Member")
            ),
            groups=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        values_list=MagicMock(return_value=["Starfleet"])
                    )
                )
            ),
            discord=SimpleNamespace(uid=1001),
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(
                            return_value=SimpleNamespace(
                                values_list=MagicMock(return_value=alts)
                            )
                        )
                    )
                )
            ),
        )
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(user=user),
            __str__=lambda self: "Jean Luc Picard",
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.get",
                return_value=char,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.aastatistics_active",
                return_value=False,
            ),
        ):
            embed = Lookup.get_lookup_embed("Jean Luc Picard")

        self.assertTrue(
            any("Discord Limited" in str(field.name) for field in embed.fields)
        )

    def test_get_unlinked_lookup_embed_should_paginate_more_than_six_fields(
        self,
    ) -> None:
        """
        Test that the _get_unlinked_lookup_embed method paginates correctly when there are more than six fields.

        :return:
        """

        char = SimpleNamespace(
            ownership_records=SimpleNamespace(
                values=MagicMock(return_value=[{"user": 1}])
            ),
            __str__=lambda self: "Wesley Crusher",
        )
        characters = [
            SimpleNamespace(
                character_name=f"Character {i}",
                character_id=1001 + i,
                corporation_id=2001,
                corporation_ticker="SFC",
            )
            for i in range(43)
        ]

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.User.objects.filter",
                return_value=[SimpleNamespace(username="Beverly Crusher")],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.lookup.EveCharacter.objects.filter",
                return_value=SimpleNamespace(
                    distinct=MagicMock(return_value=characters)
                ),
            ),
        ):
            embed = Lookup._get_unlinked_lookup_embed(char)

        self.assertTrue(
            any("Discord Limited" in str(field.name) for field in embed.fields)
        )
