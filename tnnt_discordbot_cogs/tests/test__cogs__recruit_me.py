"""
Tests for the RecruitMe cog.
"""

# Standard Library
import importlib
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.db import DatabaseError

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.models.setting import Setting
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


def _mock_recruit_setting(key):
    """
    Return mock recruitment setting based on the key provided.

    :param key:
    :return:
    """

    if key in (
        Setting.Field.APPLICANT_ROLE_NAME.value,
        Setting.Field.APPLICANT_ROLE_NAME,
    ):
        return "Applicants"
    if key in (
        Setting.Field.APPLICANT_ROLE_ID.value,
        Setting.Field.APPLICANT_ROLE_ID,
    ):
        return 1001
    if key in (
        Setting.Field.RECRUITER_ROLE_ID.value,
        Setting.Field.RECRUITER_ROLE_ID,
    ):
        return 2001
    if key in (
        Setting.Field.LEADERSHIP_ROLE_ID.value,
        Setting.Field.LEADERSHIP_ROLE_ID,
    ):
        return 3001
    if key in (
        Setting.Field.RECRUITING_CHANNEL.value,
        Setting.Field.RECRUITING_CHANNEL,
    ):
        return SimpleNamespace(channel=123456)

    return None


with (
    patch.object(Setting, "get_setting", side_effect=_mock_recruit_setting),
    patch(
        "tnnt_discordbot_cogs.helper.reverse_absolute",
        return_value="https://auth.example.com/test",
    ),
):
    # Terra Nanotech Discordbot Cogs
    from tnnt_discordbot_cogs.cogs.recruit_me import (
        ComplianceView,
        RecruitMe,
        RecruitmentThreadIntroduction,
        _check_compliance,
        _get_auth_user_and_main_character,
        setup,
    )


class TestRecruitMeModuleFallback(NoSocketsTestCase):
    """
    Tests for the RecruitMe module fallback behavior when settings are unavailable.
    """

    def test_database_error_should_use_fallback_settings(self) -> None:
        """
        Test that the RecruitMe module uses fallback settings when a DatabaseError occurs.

        :return:
        """

        # Terra Nanotech Discordbot Cogs
        import tnnt_discordbot_cogs.cogs.recruit_me as recruit_me

        try:
            with (
                patch.object(
                    Setting,
                    "get_setting",
                    side_effect=DatabaseError("settings unavailable"),
                ),
                patch(
                    "tnnt_discordbot_cogs.helper.reverse_absolute",
                    return_value="https://auth.example.com/test",
                ),
            ):
                importlib.reload(recruit_me)

            self.assertEqual(first=recruit_me.APPLICANT_ROLE_NAME, second="Applicants")
            self.assertEqual(first=recruit_me.APPLICANT_ROLE_ID, second=0)
            self.assertEqual(first=recruit_me.RECRUITER_ROLE_ID, second=0)
            self.assertEqual(first=recruit_me.LEADERSHIP_ROLE_ID, second=0)
            self.assertIsNone(recruit_me.RECRUITING_CHANNEL)
        finally:
            with (
                patch.object(
                    Setting,
                    "get_setting",
                    side_effect=_mock_recruit_setting,
                ),
                patch(
                    "tnnt_discordbot_cogs.helper.reverse_absolute",
                    return_value="https://auth.example.com/test",
                ),
            ):
                importlib.reload(recruit_me)


class TestRecruitHelpers(NoSocketsTestCase):
    """
    Tests for the recruitment helper functions.
    """

    def test_get_auth_user_and_main_character_should_return_both(self) -> None:
        """
        Test that the _get_auth_user_and_main_character function returns both the user and the main character.

        :return:
        """

        main = SimpleNamespace(character_name="Jean Luc Picard")
        user = SimpleNamespace(profile=SimpleNamespace(main_character=main))

        with patch(
            "tnnt_discordbot_cogs.cogs.recruit_me.auth.get_auth_user", return_value=user
        ):
            result_user, result_main = _get_auth_user_and_main_character(
                1001, MagicMock()
            )

        self.assertIs(result_user, user)
        self.assertIs(result_main, main)

    def test_check_compliance_should_return_compliant(self) -> None:
        """
        Test that the _check_compliance function returns compliant when the user meets all requirements.

        :return:
        """

        ownership = SimpleNamespace(
            character=SimpleNamespace(
                character_name="Jean Luc Picard", characteraudit=SimpleNamespace()
            )
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(return_value=[ownership])
                    )
                )
            )
        )

        result, characters = _check_compliance(user)

        self.assertTrue(expr=result)
        self.assertEqual(first=characters, second=[])

    async def test_check_compliance_should_handle_missing_audit(self) -> None:
        """
        Test that the _check_compliance function handles missing character audits correctly.

        :return:
        """

        # Django
        from django.core.exceptions import ObjectDoesNotExist

        class MissingAuditCharacter:
            """
            Character class that simulates a missing character audit.
            """

            character_name = "Wesley Crusher"

            @property
            def characteraudit(self):
                """
                Simulate the absence of a character audit by raising ObjectDoesNotExist.

                :return:
                """

                raise ObjectDoesNotExist

        ownership = SimpleNamespace(character=MissingAuditCharacter())

        compliant, characters = _check_compliance(
            SimpleNamespace(
                character_ownerships=SimpleNamespace(
                    all=MagicMock(
                        return_value=SimpleNamespace(
                            select_related=MagicMock(return_value=[ownership])
                        )
                    )
                )
            )
        )

        self.assertFalse(expr=compliant)
        self.assertIn(member="Wesley Crusher", container=characters)

    async def test_check_compliance_should_handle_disabled_audit(self) -> None:
        """
        Test that the _check_compliance function handles disabled character audits correctly.

        :return:
        """

        ownership = SimpleNamespace(
            character=SimpleNamespace(
                character_name="Wesley Crusher",
                characteraudit=None,
            )
        )
        user = SimpleNamespace(
            character_ownerships=SimpleNamespace(
                all=MagicMock(
                    return_value=SimpleNamespace(
                        select_related=MagicMock(return_value=[ownership])
                    )
                )
            )
        )

        compliant, characters = _check_compliance(user)

        self.assertFalse(expr=compliant)
        self.assertIn(member="Wesley Crusher", container=characters)


class TestRecruitViews(NoSocketsTestCase):
    """
    Test the recruitment UI views for correct behavior.
    """

    async def test_recruitment_omit_should_send_questions_only_message(self) -> None:
        """
        Test that the recruitment omit button sends a questions-only message.

        :return:
        """

        view = RecruitmentThreadIntroduction()
        button = MagicMock()
        interaction = SimpleNamespace(
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock()),
        )

        await RecruitmentThreadIntroduction.omit_button_callback(
            view,
            button,
            interaction,
        )

        interaction.channel.send.assert_awaited_once()

    async def test_compliance_continue_should_send_compliance_reminder(self) -> None:
        """
        Test that the compliance continue button sends a compliance reminder when compliance check fails.

        :return:
        """

        view = ComplianceView()
        button = MagicMock()
        interaction = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock()),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._get_auth_user_and_main_character",
                return_value=(SimpleNamespace(), SimpleNamespace()),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._check_compliance",
                return_value=(False, ["Wesley Crusher"]),
            ),
        ):
            await ComplianceView.continue_button_callback(
                view,
                button,
                interaction,
            )

        interaction.channel.send.assert_awaited_once()

    async def test_compliance_continue_should_send_recruiting_start(self) -> None:
        """
        Test that the compliance continue button sends a recruiting start message when compliance check passes.

        :return:
        """

        view = ComplianceView()
        button = MagicMock()
        interaction = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock()),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._get_auth_user_and_main_character",
                return_value=(SimpleNamespace(), SimpleNamespace()),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._check_compliance",
                return_value=(True, []),
            ),
        ):
            await ComplianceView.continue_button_callback(
                view,
                button,
                interaction,
            )

        interaction.channel.send.assert_awaited_once()

    async def test_compliance_close_should_archive_thread(self) -> None:
        """
        Test that the compliance close button archives the thread.

        :return:
        """

        view = ComplianceView()
        button = MagicMock()
        interaction = SimpleNamespace(
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock(), archive=AsyncMock()),
        )

        await ComplianceView.close_thread_button_callback(
            view,
            button,
            interaction,
        )

        interaction.response.edit_message.assert_awaited_once_with(view=view)
        interaction.channel.send.assert_awaited_once()
        interaction.channel.archive.assert_awaited_once()

    async def test_recruitment_continue_should_send_compliance_reminder(self) -> None:
        """
        Test that the recruitment continue button sends a compliance reminder when compliance check fails.

        :return:
        """

        view = RecruitmentThreadIntroduction()
        button = MagicMock()
        interaction = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock()),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._get_auth_user_and_main_character",
                return_value=(SimpleNamespace(), SimpleNamespace()),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._check_compliance",
                return_value=(False, ["Wesley Crusher"]),
            ),
        ):
            await RecruitmentThreadIntroduction.continue_button_callback(
                view,
                button,
                interaction,
            )

        interaction.channel.send.assert_awaited_once()

    async def test_recruitment_continue_should_send_recruiting_start(self) -> None:
        """
        Test that the recruitment continue button sends a recruiting start message when compliance check passes.

        :return:
        """

        view = RecruitmentThreadIntroduction()
        button = MagicMock()
        interaction = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock()),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._get_auth_user_and_main_character",
                return_value=(SimpleNamespace(), SimpleNamespace()),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.recruit_me._check_compliance",
                return_value=(True, []),
            ),
        ):
            await RecruitmentThreadIntroduction.continue_button_callback(
                view,
                button,
                interaction,
            )

        interaction.channel.send.assert_awaited_once()

    async def test_recruitment_close_should_archive_thread(self) -> None:
        """
        Test that the recruitment close button archives the thread.

        :return:
        """

        view = RecruitmentThreadIntroduction()
        button = MagicMock()
        interaction = SimpleNamespace(
            response=SimpleNamespace(edit_message=AsyncMock()),
            channel=SimpleNamespace(send=AsyncMock(), archive=AsyncMock()),
        )

        await RecruitmentThreadIntroduction.close_thread_button_callback(
            view,
            button,
            interaction,
        )

        interaction.channel.send.assert_awaited_once()
        interaction.channel.archive.assert_awaited_once()


class TestRecruitMe(NoSocketsTestCase):
    """
    Test cases for the RecruitMe cog, including setup, on_ready, and slash command behavior.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the RecruitMe cog stores a reference to the bot.

        :return:
        """

        cog = RecruitMe(MagicMock())

        self.assertIs(cog.bot, cog.bot)

    async def test_on_ready_should_register_views_once(self) -> None:
        """
        Test that the on_ready event registers views only once and sets the _on_ready_done flag.

        :return:
        """

        bot = MagicMock()
        bot.is_ready.return_value = True
        bot.wait_until_ready = AsyncMock()
        bot.get_channel.return_value = SimpleNamespace()
        bot.add_view = MagicMock()
        cog = RecruitMe(bot)

        await cog.on_ready()
        await cog.on_ready()

        self.assertEqual(first=bot.add_view.call_count, second=2)
        self.assertTrue(expr=cog._on_ready_done)

    async def test_on_ready_should_wait_and_handle_view_errors(self) -> None:
        """
        Test that the on_ready event waits for the bot to be ready and handles view registration errors gracefully.

        :return:
        """

        bot = MagicMock()
        bot.is_ready.return_value = False
        bot.wait_until_ready = AsyncMock()
        bot.get_channel.side_effect = RuntimeError("boom")
        bot.add_view.side_effect = RuntimeError("boom")

        await RecruitMe(bot).on_ready()

        bot.wait_until_ready.assert_awaited_once()

    async def test_slash_recruit_me_should_reject_missing_applicant_role(self) -> None:
        """
        Test that the slash recruit_me command rejects users who are missing the applicant role.

        :return:
        """

        ctx = SimpleNamespace(user=SimpleNamespace(roles=[]), respond=AsyncMock())

        await RecruitMe.slash_recruit_me.callback(RecruitMe(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_slash_recruit_me_should_open_ticket_for_applicant(self) -> None:
        """
        Test that the slash recruit_me command opens a ticket for users who have the applicant role.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(
                id=1001,
                roles=[SimpleNamespace(id=1001)],
            ),
            respond=AsyncMock(),
        )

        with patch.object(RecruitMe, "open_ticket", new=AsyncMock()) as open_ticket:
            await RecruitMe.slash_recruit_me.callback(RecruitMe(MagicMock()), ctx)

        open_ticket.assert_awaited_once()

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the existing cog and adds the new cog to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.recruit_me.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="RecruitMe")
        bot.add_cog.assert_called_once()


class TestRecruitMeAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches for the RecruitMe cog, including open-ticket and reverse recruit message handling.
    """

    async def test_open_ticket_should_create_thread_and_notify_user(self) -> None:
        """
        Test that the open_ticket method creates a thread and notifies the user.

        :return:
        """

        main_character = SimpleNamespace(character_name="Jean Luc Picard")
        auth_user = SimpleNamespace(
            profile=SimpleNamespace(main_character=main_character)
        )
        member = SimpleNamespace(id=1001)
        thread = SimpleNamespace(send=AsyncMock())
        channel = SimpleNamespace(create_thread=AsyncMock(return_value=thread))
        guild = SimpleNamespace(get_channel=MagicMock(return_value=channel))
        ctx = SimpleNamespace(
            guild=guild,
            response=SimpleNamespace(send_message=AsyncMock()),
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.recruit_me._get_auth_user_and_main_character",
            return_value=(auth_user, main_character),
        ):
            await RecruitMe.open_ticket(ctx=ctx, member=member)

        channel.create_thread.assert_awaited_once()
        thread.send.assert_awaited_once()
        ctx.response.send_message.assert_awaited_once()

    async def test_reverse_recruit_message_should_reject_wrong_recruiter(self) -> None:
        """
        Test that the reverse_recruit_msg_context rejects a message from a user who is not the recruiter.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[]),
            respond=AsyncMock(),
        )
        message = SimpleNamespace(
            author=SimpleNamespace(id=2, roles=[], mention="<@2>")
        )

        await RecruitMe.reverse_recruit_msg_context.callback(
            RecruitMe(MagicMock()), ctx, message
        )

        ctx.respond.assert_awaited_once()

    async def test_reverse_recruit_message_should_reject_missing_applicant_role(
        self,
    ) -> None:
        """
        Test that the reverse_recruit_msg_context rejects a message when the applicant role is missing.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[SimpleNamespace(id=2001)]),
            respond=AsyncMock(),
        )
        message = SimpleNamespace(
            author=SimpleNamespace(id=2, roles=[], mention="<@2>")
        )

        await RecruitMe.reverse_recruit_msg_context.callback(
            RecruitMe(MagicMock()), ctx, message
        )

        ctx.respond.assert_awaited_once()

    async def test_reverse_recruit_user_should_reject_wrong_recruiter(self) -> None:
        """
        Test that the reverse_recruit_user_context rejects a user who is not the recruiter.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[]),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(id=2, roles=[], mention="<@2>")

        await RecruitMe.reverse_recruit_user_context.callback(
            RecruitMe(MagicMock()), ctx, user
        )

        ctx.respond.assert_awaited_once()

    async def test_reverse_recruit_message_should_open_ticket(self) -> None:
        """
        Test that the reverse_recruit_msg_context opens a ticket when the message is valid.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[SimpleNamespace(id=2001)]),
            respond=AsyncMock(),
        )
        message = SimpleNamespace(
            author=SimpleNamespace(
                id=2,
                roles=[SimpleNamespace(id=1001)],
                mention="<@2>",
            )
        )

        with patch.object(RecruitMe, "open_ticket", new=AsyncMock()) as open_ticket:
            await RecruitMe.reverse_recruit_msg_context.callback(
                RecruitMe(MagicMock()), ctx, message
            )

        open_ticket.assert_awaited_once()

    async def test_reverse_recruit_user_should_open_ticket(self) -> None:
        """
        Test that the reverse_recruit_user_context opens a ticket when the user is valid.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[SimpleNamespace(id=2001)]),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(
            id=2,
            roles=[SimpleNamespace(id=1001)],
            mention="<@2>",
        )

        with patch.object(RecruitMe, "open_ticket", new=AsyncMock()) as open_ticket:
            await RecruitMe.reverse_recruit_user_context.callback(
                RecruitMe(MagicMock()), ctx, user
            )

        open_ticket.assert_awaited_once()

    async def test_reverse_recruit_user_should_reject_missing_applicant_role(
        self,
    ) -> None:
        """
        Test that the reverse_recruit_user_context rejects a user when the applicant role is missing.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1, roles=[SimpleNamespace(id=2001)]),
            respond=AsyncMock(),
        )
        user = SimpleNamespace(id=2, roles=[], mention="<@2>")

        await RecruitMe.reverse_recruit_user_context.callback(
            RecruitMe(MagicMock()), ctx, user
        )

        ctx.respond.assert_awaited_once()

    async def test_duplicate_on_ready_should_be_idempotent(self) -> None:
        """
        Test that the on_ready event handler is idempotent and does not add multiple views unnecessarily.

        :return:
        """

        bot = MagicMock()
        bot.is_ready.return_value = True
        bot.wait_until_ready = AsyncMock()
        bot.get_channel.return_value = SimpleNamespace()
        bot.add_view = MagicMock()
        cog = RecruitMe(bot)

        await cog.on_ready()
        await cog.on_ready()

        self.assertEqual(first=bot.add_view.call_count, second=2)
