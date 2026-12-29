"""
Tests for the Locate cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Third Party
from discord.ext import commands

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.locate import Locator, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestLocator(NoSocketsTestCase):
    """
    Tests for the Locator cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the Locator cog stores the bot reference correctly.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Locator(bot).bot, bot)

    def test_get_locate_channels_should_return_channel_ids(self) -> None:
        """
        Test that the _get_locate_channels method returns the correct channel IDs.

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

        setting = SimpleNamespace(locate_channels=qs)
        with patch(
            "tnnt_discordbot_cogs.cogs.locate.Setting.objects.filter",
            return_value=SimpleNamespace(first=MagicMock(return_value=setting)),
        ):
            channels = Locator._get_locate_channels()

        self.assertEqual(first=channels, second=[123, 456])

    def test_get_locate_channels_should_return_empty_list(self) -> None:
        """
        Test that the _get_locate_channels method returns an empty list when no channels are configured.

        :return:
        """

        qs = SimpleNamespace(all=MagicMock(return_value=[]))

        setting = SimpleNamespace(locate_channels=qs)
        with patch(
            "tnnt_discordbot_cogs.cogs.locate.Setting.objects.filter",
            return_value=SimpleNamespace(first=MagicMock(return_value=setting)),
        ):
            channels = Locator._get_locate_channels()

        self.assertEqual(first=channels, second=[])

    def test_get_locate_embeds_should_return_empty_list_for_no_alts(self) -> None:
        """
        Test that the _get_locate_embeds method returns an empty list when the character has no alternate characters.

        :return:
        """

        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = (
            []
        )

        embeds = Locator._get_locate_embeds(char)

        self.assertEqual(first=embeds, second=[])

    async def test_locate_should_report_missing_character(self) -> None:
        """
        Test that the locate command reports a missing character.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        with patch(
            "tnnt_discordbot_cogs.cogs.locate.EveCharacter.objects.get",
            side_effect=__import__(
                "tnnt_discordbot_cogs.cogs.locate", fromlist=["EveCharacter"]
            ).EveCharacter.DoesNotExist,
        ):

            await Locator.locate.callback(Locator(MagicMock()), ctx, "Missing")

        ctx.respond.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing cog and adds the new cog.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.locate.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Locator")
        bot.add_cog.assert_called_once()

    async def test_locate_should_reject_disallowed_channel(self) -> None:
        """
        Test that the locate command rejects execution in a disallowed channel.

        :return:
        """

        ctx = SimpleNamespace(
            channel=SimpleNamespace(id=999),
            respond=AsyncMock(),
        )

        with patch.object(Locator, "_get_locate_channels", return_value=[123]):
            try:
                await Locator.locate.callback(
                    Locator(MagicMock()), ctx, "Jean Luc Picard"
                )
            except commands.CheckFailure as error:
                self.assertIn("Not an Allowed Channel", str(error))
            else:
                self.fail("Locate did not reject a disallowed channel")


class TestLocateAdditionalBranches(NoSocketsTestCase):
    """
    Tests for additional branches of the Locator cog.
    """

    def test_get_locate_embeds_should_return_empty_without_alt_queryset(self) -> None:
        """
        Test that the _get_locate_embeds method returns an empty list when the character has no alternate characters.

        :return:
        """

        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = (
            []
        )

        embeds = Locator._get_locate_embeds(char)

        self.assertEqual(first=embeds, second=[])

    def test_get_locate_embeds_should_handle_alt_without_token(self) -> None:
        """
        Test that the _get_locate_embeds method handles an alternate character without a token.

        :return:
        """

        alt_character = SimpleNamespace(
            character=SimpleNamespace(
                character_id=1001,
                character_name="Jean Luc Picard",
                corporation_id=2001,
                corporation_name="Starfleet",
            )
        )
        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = [
            alt_character
        ]

        with patch(
            "tnnt_discordbot_cogs.cogs.locate.Token.get_token", return_value=None
        ):
            embeds = Locator._get_locate_embeds(char)

        self.assertGreater(a=len(embeds), b=0)

    def test_get_locate_embeds_should_build_online_embed(self) -> None:
        """
        Test that the _get_locate_embeds method builds an embed for an online alternate character.

        :return:
        """

        alt_character = SimpleNamespace(
            character=SimpleNamespace(
                character_id=1001,
                character_name="Jean Luc Picard",
                corporation_id=2001,
                corporation_name="Starfleet",
            )
        )
        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = [
            alt_character
        ]

        online = SimpleNamespace(
            online=True,
            last_login=MagicMock(strftime=MagicMock(return_value="2026-01-01 12:00")),
            last_logout=MagicMock(strftime=MagicMock(return_value="2026-01-01 11:00")),
        )
        location = SimpleNamespace(solar_system_id=30000142)
        ship = SimpleNamespace(ship_type_id=587)

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.Token.get_token",
                return_value=MagicMock(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_online",
                return_value=online,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_location",
                return_value=location,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_ship",
                return_value=ship,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.SolarSystem.objects.get",
                return_value=SimpleNamespace(name="Jita"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ItemType.objects.get",
                return_value=SimpleNamespace(name="Rifter"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.evewho.character_url",
                return_value="https://evewho/character",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.evewho.corporation_url",
                return_value="https://evewho/corporation",
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.dotlan.solar_system_url",
                return_value="https://dotlan/system",
            ),
        ):
            embeds = Locator._get_locate_embeds(char)

        self.assertGreater(a=len(embeds), b=0)

    def test_get_locate_embeds_should_handle_offline_and_esi_exceptions(self) -> None:
        """
        Test that the _get_locate_embeds method handles an offline alternate character and ESI exceptions.

        :return:
        """

        alt_character = SimpleNamespace(
            character=SimpleNamespace(
                character_id=1001,
                character_name="Jean Luc Picard",
                corporation_id=2001,
                corporation_name="Starfleet",
            )
        )
        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = [
            alt_character
        ]

        online = SimpleNamespace(
            online=False,
            last_login=MagicMock(strftime=MagicMock(return_value="2026-01-01 12:00")),
            last_logout=MagicMock(strftime=MagicMock(return_value="2026-01-01 11:00")),
        )
        location = SimpleNamespace(solar_system_id=30000142)
        ship = SimpleNamespace(ship_type_id=587)

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.Token.get_token",
                return_value=MagicMock(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_online",
                return_value=online,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_location",
                return_value=location,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_ship",
                return_value=ship,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.SolarSystem.objects.get",
                return_value=SimpleNamespace(name="Jita"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ItemType.objects.get",
                return_value=SimpleNamespace(name="Rifter"),
            ),
        ):
            embeds = Locator._get_locate_embeds(char)

        self.assertGreater(a=len(embeds), b=0)

    def test_get_locate_embeds_should_handle_missing_online_fields(self) -> None:
        """
        Test that the _get_locate_embeds method handles an alternate character with missing online fields.

        :return:
        """

        alt_character = SimpleNamespace(
            character=SimpleNamespace(
                character_id=1001,
                character_name="Jean Luc Picard",
                corporation_id=2001,
                corporation_name="Starfleet",
            )
        )
        char = MagicMock()
        char.character_ownership.user.character_ownerships.all.return_value.select_related.return_value = [
            alt_character
        ]

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.Token.get_token",
                return_value=MagicMock(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_online",
                return_value=SimpleNamespace(),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_location",
                return_value=SimpleNamespace(solar_system_id=30000142),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ESIHandler.get_characters_character_id_ship",
                return_value=SimpleNamespace(ship_type_id=587),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.SolarSystem.objects.get",
                return_value=SimpleNamespace(name="Jita"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.locate.ItemType.objects.get",
                return_value=SimpleNamespace(name="Rifter"),
            ),
        ):
            embeds = Locator._get_locate_embeds(char)

        self.assertGreater(a=len(embeds), b=0)

    async def test_locate_should_handle_unlinked_character(self) -> None:
        """
        Test that the locate command handles an unlinked character.

        :return:
        """

        # Django
        from django.core.exceptions import ObjectDoesNotExist

        class UnlinkedProfile:
            @property
            def main_character(self):
                raise ObjectDoesNotExist

        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(profile=UnlinkedProfile())
            )
        )
        ctx = SimpleNamespace(respond=AsyncMock())

        with patch(
            "tnnt_discordbot_cogs.cogs.locate.EveCharacter.objects.get",
            return_value=char,
        ):
            await Locator.locate.callback(Locator(MagicMock()), ctx, "Jean Luc Picard")

        ctx.respond.assert_awaited_once()

    async def test_locate_should_handle_unknown_discord_link(self) -> None:
        """
        Test that the locate command handles an unknown Discord link.

        :return:
        """

        main = SimpleNamespace(character_name="Jean Luc Picard")
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    profile=SimpleNamespace(main_character=main),
                    discord=SimpleNamespace(uid=1001),
                )
            )
        )
        ctx = SimpleNamespace(respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.EveCharacter.objects.get",
                return_value=char,
            ),
            patch.object(Locator, "_get_locate_embeds", return_value=[]),
        ):
            await Locator.locate.callback(Locator(MagicMock()), ctx, "Jean Luc Picard")

        self.assertGreaterEqual(a=ctx.respond.await_count, b=1)

    async def test_locate_should_respond_with_generated_embeds(self) -> None:
        """
        Test that the locate command responds with generated embeds.

        :return:
        """

        main = SimpleNamespace(character_name="Jean Luc Picard")
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    profile=SimpleNamespace(main_character=main),
                    discord=SimpleNamespace(uid=1001),
                )
            )
        )
        ctx = SimpleNamespace(respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.EveCharacter.objects.get",
                return_value=char,
            ),
            patch.object(
                Locator,
                "_get_locate_embeds",
                return_value=[SimpleNamespace(), SimpleNamespace()],
            ),
        ):
            await Locator.locate.callback(Locator(MagicMock()), ctx, "Jean Luc Picard")

        self.assertGreaterEqual(a=ctx.respond.await_count, b=3)

    async def test_locate_should_handle_missing_discord_property(self) -> None:
        """
        Test that the locate command handles a character with a missing Discord property.

        :return:
        """

        class MissingDiscord:
            """
            Represents a Discord object with a missing UID property.
            """

            @property
            def uid(self):
                """
                Get the UID of the Discord object.

                :return:
                """

                raise Exception("missing")

        main = SimpleNamespace(character_name="Jean Luc Picard")
        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    profile=SimpleNamespace(main_character=main),
                    discord=MissingDiscord(),
                )
            )
        )
        ctx = SimpleNamespace(respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.locate.EveCharacter.objects.get",
                return_value=char,
            ),
            patch.object(Locator, "_get_locate_embeds", return_value=[]),
        ):
            await Locator.locate.callback(Locator(MagicMock()), ctx, "Jean Luc Picard")

        ctx.respond.assert_awaited()
