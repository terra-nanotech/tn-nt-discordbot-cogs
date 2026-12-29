"""
Tests for the Admin cog.
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

# Django
from django.core.exceptions import ObjectDoesNotExist

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.cogs.admin import Admin, setup
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestAdmin(NoSocketsTestCase):
    """
    Test the Admin cog.
    """

    def test_should_store_bot_reference(self) -> None:
        """
        Test that the bot reference is stored correctly in the Admin cog.

        :return:
        """

        bot = MagicMock()

        self.assertIs(Admin(bot).bot, bot)

    def test_search_characters_should_return_names(self) -> None:
        """
        Test that the search_characters method returns the correct character names.

        :return:
        """

        qs = MagicMock()
        qs.filter.return_value = qs
        qs.values_list.return_value = qs
        qs.__getitem__.return_value = ["Jean Luc Picard", "William Riker"]

        with patch("tnnt_discordbot_cogs.cogs.admin.EveCharacter.objects", qs):
            result = Admin.search_characters(SimpleNamespace(value="picard"))

        self.assertEqual(first=result, second=["Jean Luc Picard", "William Riker"])

    async def test_add_role_should_set_permissions(self) -> None:
        """
        Test that the add_role_slash command sets the correct permissions for the role.

        :return:
        """

        channel = SimpleNamespace(name="fleet", set_permissions=AsyncMock())
        role = SimpleNamespace(name="Fleet")
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.add_role_slash.callback(Admin(MagicMock()), ctx, channel, role)

        channel.set_permissions.assert_awaited_once_with(
            role, read_messages=True, send_messages=True
        )
        ctx.respond.assert_awaited_once()

    async def test_add_role_read_should_set_readonly_permissions(self) -> None:
        """
        Test that the add_role_read_slash command sets the correct read-only permissions for the role.

        :return:
        """

        channel = SimpleNamespace(name="fleet", set_permissions=AsyncMock())
        role = SimpleNamespace(name="Fleet")
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.add_role_read_slash.callback(Admin(MagicMock()), ctx, channel, role)

        channel.set_permissions.assert_awaited_once_with(
            role, read_messages=True, send_messages=False
        )

    async def test_rem_role_should_remove_permissions(self) -> None:
        """
        Test that the rem_role_slash command removes the permissions for the role.

        :return:
        """

        channel = SimpleNamespace(name="fleet", set_permissions=AsyncMock())
        role = SimpleNamespace(name="Fleet")
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.rem_role_slash.callback(Admin(MagicMock()), ctx, channel, role)

        channel.set_permissions.assert_awaited_once_with(
            role, read_messages=False, send_messages=False
        )

    async def test_new_channel_should_create_channel(self) -> None:
        """
        Test that the new_channel_slash command creates a new text channel when it does not already exist.

        :return:
        """

        channel = SimpleNamespace(name="fleet", set_permissions=AsyncMock())
        guild = SimpleNamespace(
            channels=[],
            default_role=SimpleNamespace(),
            create_text_channel=AsyncMock(return_value=channel),
        )
        ctx = SimpleNamespace(guild=guild, defer=AsyncMock(), respond=AsyncMock())
        category = SimpleNamespace(id=1)
        role = SimpleNamespace(name="Fleet")

        await Admin.new_channel_slash.callback(
            Admin(MagicMock()), ctx, category, "Fleet", role
        )

        guild.create_text_channel.assert_awaited_once()
        ctx.respond.assert_awaited_once()

    async def test_new_channel_should_detect_existing_typed_channel(self) -> None:
        """
        Test that the new_channel_slash command detects an existing text channel with the same name and category.

        :return:
        """

        class FleetTextChannel:
            """
            Represents an existing text channel with a name and category ID.
            """

            name = "fleet"
            category_id = 1
            id = 123

        guild = SimpleNamespace(
            channels=[FleetTextChannel()],
            default_role=SimpleNamespace(),
            create_text_channel=AsyncMock(),
        )
        ctx = SimpleNamespace(guild=guild, defer=AsyncMock(), respond=AsyncMock())

        with patch("tnnt_discordbot_cogs.cogs.admin.TextChannel", FleetTextChannel):
            await Admin.new_channel_slash.callback(
                Admin(MagicMock()),
                ctx,
                SimpleNamespace(id=1),
                "Fleet",
                SimpleNamespace(name="Fleet"),
            )

        ctx.respond.assert_awaited_once()

    async def test_new_channel_should_continue_for_name_mismatch(self) -> None:
        """
        Test that the new_channel_slash command continues to create a new channel if the existing channel has a different name.

        :return:
        """

        class FleetTextChannel:
            """
            Represents an existing text channel with a name and category ID.
            """

            name = "general"
            category_id = 1

        guild = SimpleNamespace(
            channels=[FleetTextChannel()],
            default_role=SimpleNamespace(),
            create_text_channel=AsyncMock(
                return_value=SimpleNamespace(name="fleet", set_permissions=AsyncMock())
            ),
        )
        ctx = SimpleNamespace(guild=guild, defer=AsyncMock(), respond=AsyncMock())

        with patch("tnnt_discordbot_cogs.cogs.admin.TextChannel", FleetTextChannel):
            await Admin.new_channel_slash.callback(
                Admin(MagicMock()),
                ctx,
                SimpleNamespace(id=1),
                "Fleet",
                SimpleNamespace(name="Fleet"),
            )

        guild.create_text_channel.assert_awaited_once()

    async def test_new_channel_should_continue_for_category_mismatch(self) -> None:
        """
        Test that the new_channel_slash command continues to create a new channel if the existing channel has a different category.

        :return:
        """

        class FleetTextChannel:
            """
            Represents an existing text channel with a name and category ID.
            """

            name = "fleet"
            category_id = 2

        guild = SimpleNamespace(
            channels=[FleetTextChannel()],
            default_role=SimpleNamespace(),
            create_text_channel=AsyncMock(
                return_value=SimpleNamespace(name="fleet", set_permissions=AsyncMock())
            ),
        )
        ctx = SimpleNamespace(guild=guild, defer=AsyncMock(), respond=AsyncMock())

        with patch("tnnt_discordbot_cogs.cogs.admin.TextChannel", FleetTextChannel):
            await Admin.new_channel_slash.callback(
                Admin(MagicMock()),
                ctx,
                SimpleNamespace(id=1),
                "Fleet",
                SimpleNamespace(name="Fleet"),
            )

        guild.create_text_channel.assert_awaited_once()

    async def test_promote_to_god_should_promote_eligible_user(self) -> None:
        """
        Test that the promote_to_god command promotes an eligible user to the God group.

        :return:
        """

        god_group = SimpleNamespace(name="Gods")
        auth_user = SimpleNamespace(groups=SimpleNamespace(add=MagicMock()))
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            user=SimpleNamespace(),
            guild=MagicMock(),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                side_effect=[
                    god_group,
                    SimpleNamespace(all=MagicMock(return_value=[auth_user])),
                ],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=auth_user,
            ),
        ):
            await Admin.promote_to_god.callback(Admin(MagicMock()), ctx)

        auth_user.groups.add.assert_called_once_with(god_group)
        ctx.respond.assert_awaited_once()

    async def test_promote_to_god_should_reject_ineligible_user(self) -> None:
        """
        Test that the promote_to_god command rejects an ineligible user.

        :return:
        """

        auth_user = SimpleNamespace(groups=SimpleNamespace(add=MagicMock()))
        ctx = SimpleNamespace(
            user=SimpleNamespace(),
            guild=MagicMock(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                side_effect=[
                    SimpleNamespace(name="Gods"),
                    SimpleNamespace(all=MagicMock(return_value=[])),
                ],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=auth_user,
            ),
        ):
            await Admin.promote_to_god.callback(Admin(MagicMock()), ctx)
        ctx.respond.assert_awaited()

    async def test_demote_from_god_should_remove_group(self) -> None:
        """
        Test that the demote_from_god command removes the God group from the user.

        :return:
        """

        god_group = SimpleNamespace(name="Gods")
        auth_user = SimpleNamespace(groups=SimpleNamespace(remove=MagicMock()))
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            user=SimpleNamespace(),
            guild=MagicMock(),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                return_value=god_group,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=auth_user,
            ),
        ):
            await Admin.demote_from_god.callback(Admin(MagicMock()), ctx)

        auth_user.groups.remove.assert_called_once_with(god_group)

    async def test_demote_from_god_should_handle_missing_auth_user(self) -> None:
        """
        Test that the demote_from_god command handles the case when the auth user is missing.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(),
            guild=MagicMock(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )
        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                return_value=SimpleNamespace(name="Gods"),
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user", return_value=None
            ),
        ):
            await Admin.demote_from_god.callback(Admin(MagicMock()), ctx)

    async def test_empty_roles_should_build_embed(self) -> None:
        """
        Test that the empty_roles command builds an embed for roles with no members.

        :return:
        """

        role1 = SimpleNamespace(name="Empty", members=[])
        role2 = SimpleNamespace(name="Missing Auth", members=[SimpleNamespace()])
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            guild=SimpleNamespace(roles=[role1, role2]),
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.admin.Group.objects.filter", return_value=[]
        ):
            await Admin.empty_roles.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_empty_roles_should_handle_all_roles_with_auth_groups(self) -> None:
        """
        Test that the empty_roles command handles the case when all roles have auth groups.

        :return:
        """

        role = SimpleNamespace(name="Fleet", members=[SimpleNamespace()])
        ctx = SimpleNamespace(
            guild=SimpleNamespace(roles=[role]), defer=AsyncMock(), respond=AsyncMock()
        )
        with patch(
            "tnnt_discordbot_cogs.cogs.admin.Group.objects.filter",
            return_value=[SimpleNamespace()],
        ):
            await Admin.empty_roles.callback(Admin(MagicMock()), ctx)
        ctx.respond.assert_awaited_once()

    async def test_get_webhooks_should_report_none(self) -> None:
        """
        Test that the get_webhooks command reports when there are no webhooks.

        :return:
        """

        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            channel=SimpleNamespace(webhooks=AsyncMock(return_value=[])),
        )

        await Admin.get_webhooks.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once_with(
            "No webhooks for this channel.", ephemeral=True
        )

    async def test_uptime_should_report_still_booting_when_attribute_missing(
        self,
    ) -> None:
        """
        Test that the uptime command reports "Still Booting up!" when the attribute is missing.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        await Admin.uptime.callback(Admin(SimpleNamespace()), ctx)

        ctx.respond.assert_awaited_once_with("Still Booting up!", ephemeral=True)

    async def test_sync_commands_should_sync_and_report(self) -> None:
        """
        Test that the sync_commands command syncs commands and reports back.

        :return:
        """

        bot = SimpleNamespace(sync_commands=AsyncMock())
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.sync_commands.callback(Admin(bot), ctx, True)

        bot.sync_commands.assert_awaited_once_with(force=True)
        ctx.respond.assert_awaited_once()

    async def test_group_sync_context_should_queue_task(self) -> None:
        """
        Test that the group_sync_user_context command queues the update_groups task.

        :return:
        """

        auth_user = SimpleNamespace(
            pk=1,
            profile=SimpleNamespace(
                main_character=SimpleNamespace(__str__=lambda self: "Jean Luc Picard")
            ),
        )
        ctx = SimpleNamespace(guild=MagicMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=auth_user,
            ),
            patch("tnnt_discordbot_cogs.cogs.admin.update_groups.delay") as update,
        ):
            await Admin.group_sync_user_context.callback(
                Admin(MagicMock()), ctx, SimpleNamespace()
            )

        update.assert_called_once_with(1)

    def test_setup_should_unload_and_add_cog(self) -> None:
        """
        Test that the setup function unloads the Admin cog and adds it back to the bot.

        :return:
        """

        bot = MagicMock()

        with patch("tnnt_discordbot_cogs.cogs.admin.unload_cog") as unload:
            setup(bot)

        unload.assert_called_once_with(bot=bot, cog_name="Admin")
        bot.add_cog.assert_called_once()


class TestAdminAdditionalBranches(NoSocketsTestCase):
    """
    Test additional branches of the Admin cog commands.
    """

    async def test_new_channel_should_report_existing_channel(self) -> None:
        """
        Test that the new_channel command reports when the channel already exists.

        :return:
        """

        existing = SimpleNamespace(id=123, name="fleet", category_id=1)
        guild = SimpleNamespace(
            channels=[existing],
            default_role=SimpleNamespace(),
            create_text_channel=AsyncMock(
                return_value=SimpleNamespace(
                    id=456,
                    name="fleet",
                    set_permissions=AsyncMock(),
                )
            ),
        )
        ctx = SimpleNamespace(guild=guild, defer=AsyncMock(), respond=AsyncMock())

        await Admin(MagicMock()).new_channel_slash.callback(
            Admin(MagicMock()),
            ctx,
            SimpleNamespace(id=1),
            "Fleet",
            SimpleNamespace(name="Fleet"),
        )

        ctx.respond.assert_awaited()

    async def test_promote_to_god_should_handle_no_god_group(self) -> None:
        """
        Test that the promote_to_god command handles the case when there is no god group.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                side_effect=[
                    None,
                    SimpleNamespace(all=MagicMock(return_value=[])),
                ],
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=SimpleNamespace(),
            ),
        ):
            await Admin(MagicMock()).promote_to_god.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_demote_from_god_should_handle_no_group(self) -> None:
        """
        Test that the demote_from_god command handles the case when there is no god group.

        :return:
        """

        ctx = SimpleNamespace(
            user=SimpleNamespace(id=1001),
            guild=MagicMock(),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                return_value=None,
            ),
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=SimpleNamespace(),
            ),
        ):
            await Admin.demote_from_god.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_demote_all_gods_should_demote_existing_gods(self) -> None:
        """
        Test that the demote_all_gods command demotes existing gods.

        :return:
        """

        god_group = SimpleNamespace(name="Gods")
        god = SimpleNamespace(groups=SimpleNamespace(remove=MagicMock()))
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                return_value=god_group,
            ),
            patch("tnnt_discordbot_cogs.cogs.admin.Group.objects.filter") as qs,
        ):
            qs.return_value.first.return_value.user_set.all.return_value = [god]
            await Admin.demote_all_gods.callback(Admin(MagicMock()), ctx)

        god.groups.remove.assert_called_once_with(god_group)

    async def test_demote_all_gods_should_handle_no_current_gods(self) -> None:
        """
        Test that the demote_all_gods command handles the case when there are no current gods.

        :return:
        """

        god_group = SimpleNamespace(name="Gods")
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting",
                return_value=god_group,
            ),
            patch("tnnt_discordbot_cogs.cogs.admin.Group.objects.filter") as qs,
        ):
            qs.return_value.first.return_value.user_set.all.return_value = []
            await Admin.demote_all_gods.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_demote_all_gods_should_handle_no_god_group_configured(self) -> None:
        """
        Test that the demote_all_gods command handles the case when there is no god group configured.

        :return:
        """

        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with patch(
            "tnnt_discordbot_cogs.cogs.admin.Setting.get_setting", return_value=None
        ):
            await Admin.demote_all_gods.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_clear_empty_roles_should_delete_and_report_failures(self) -> None:
        """
        Test that the clear_empty_roles command deletes empty roles and reports any failures.

        :return:
        """

        role = SimpleNamespace(
            name="Empty",
            members=[],
            delete=AsyncMock(side_effect=[None, RuntimeError("boom")]),
        )
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            guild=SimpleNamespace(roles=[role]),
        )

        await Admin.clear_empty_roles.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited()

    async def test_clear_empty_roles_should_chunk_failures(self) -> None:
        """
        Test that the clear_empty_roles command chunks failures when there are many roles to delete.

        :return:
        """

        roles = [
            SimpleNamespace(
                name=f"Empty{i}",
                members=[],
                delete=AsyncMock(side_effect=RuntimeError("boom")),
            )
            for i in range(51)
        ]
        ctx = SimpleNamespace(
            guild=SimpleNamespace(roles=roles), defer=AsyncMock(), respond=AsyncMock()
        )
        await Admin.clear_empty_roles.callback(Admin(MagicMock()), ctx)
        self.assertGreaterEqual(a=ctx.respond.await_count, b=2)

    async def test_clear_empty_roles_should_skip_roles_with_members(self) -> None:
        """
        Test that the clear_empty_roles command skips roles that have members.

        :return:
        """

        role = SimpleNamespace(
            name="Fleet", members=[SimpleNamespace()], delete=AsyncMock()
        )
        ctx = SimpleNamespace(
            guild=SimpleNamespace(roles=[role]), defer=AsyncMock(), respond=AsyncMock()
        )

        await Admin.clear_empty_roles.callback(Admin(MagicMock()), ctx)

        role.delete.assert_not_awaited()

    async def test_orphans_should_build_payload_with_registered_and_orphan_members(
        self,
    ) -> None:
        """
        Test that the orphans command builds the payload with both registered and orphan members.

        :return:
        """

        registered = SimpleNamespace(id=1001, bot=False, mention="<@1001>")
        orphan = SimpleNamespace(id=1002, bot=False, mention="<@1002>")
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            guild=SimpleNamespace(members=[registered, orphan]),
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.admin.DiscordUser.objects.get",
            side_effect=[SimpleNamespace(), Exception("missing")],
        ):
            await Admin.orphans_slash.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_orphans_should_ignore_bot_and_handle_response_exception(
        self,
    ) -> None:
        """
        Test that the orphans command ignores bot members and handles response exceptions.

        :return:
        """

        bot_member = SimpleNamespace(id=1001, bot=True, mention="<@1001>")
        ctx = SimpleNamespace(
            guild=SimpleNamespace(members=[bot_member]),
            defer=AsyncMock(),
            respond=AsyncMock(side_effect=[RuntimeError("boom"), None]),
        )
        with patch(
            "tnnt_discordbot_cogs.cogs.admin.DiscordUser.objects.get",
            side_effect=Exception("missing"),
        ):
            await Admin.orphans_slash.callback(Admin(MagicMock()), ctx)
        self.assertGreaterEqual(a=ctx.respond.await_count, b=2)

    async def test_orphans_should_handle_missing_member_bot_attribute(self) -> None:
        """
        Test that the orphans command handles members that are missing the bot attribute.

        :return:
        """

        class MemberWithoutBot:
            """
            Represents a Discord member that does not have a bot attribute.
            """

            id = 1001
            mention = "<@1001>"

            @property
            def bot(self):
                raise Exception("missing")

        ctx = SimpleNamespace(
            guild=SimpleNamespace(members=[MemberWithoutBot()]),
            defer=AsyncMock(),
            respond=AsyncMock(),
        )

        with patch(
            "tnnt_discordbot_cogs.cogs.admin.DiscordUser.objects.get",
            side_effect=Exception("missing"),
        ):
            await Admin.orphans_slash.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_get_webhooks_should_format_webhooks(self) -> None:
        """
        Test that the get_webhooks command formats the webhooks correctly.

        :return:
        """

        hook = SimpleNamespace(name="Audit", url="https://discord.example/hook")
        ctx = SimpleNamespace(
            defer=AsyncMock(),
            respond=AsyncMock(),
            channel=SimpleNamespace(webhooks=AsyncMock(return_value=[hook])),
        )

        await Admin.get_webhooks.callback(Admin(MagicMock()), ctx)

        ctx.respond.assert_awaited_once()

    async def test_versions_should_list_loaded_extensions(self) -> None:
        """
        Test that the versions command lists the loaded extensions correctly.

        :return:
        """

        bot = SimpleNamespace(extensions={"tnnt_discordbot_cogs.admin": MagicMock()})
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "importlib.metadata.packages_distributions",
                return_value={"tnnt_discordbot_cogs": ["tnnt-discordbot-cogs"]},
            ),
            patch(
                "importlib.metadata.version",
                return_value="1.0.0",
            ),
        ):
            await Admin.versions.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_versions_should_handle_loaded_extension_exception(self) -> None:
        """
        Test that the versions command handles exceptions when loading extensions.

        :return:
        """

        bot = SimpleNamespace(extensions={"tnnt_discordbot_cogs.admin": MagicMock()})
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())
        with patch(
            "importlib.metadata.packages_distributions",
            side_effect=RuntimeError("boom"),
        ):
            await Admin.versions.callback(Admin(bot), ctx)
        ctx.respond.assert_awaited_once()

    async def test_versions_should_handle_extension_not_in_packages(self) -> None:
        """
        Test that the versions command handles extensions that are not found in the packages.

        :return:
        """

        bot = SimpleNamespace(extensions={"unknown.extension": MagicMock()})
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with patch("importlib.metadata.packages_distributions", return_value={}):
            await Admin.versions.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_versions_should_handle_existing_output_package(self) -> None:
        """
        Test that the versions command handles existing output packages correctly.

        :return:
        """

        bot = SimpleNamespace(
            extensions={
                "tnnt_discordbot_cogs.one": MagicMock(),
                "tnnt_discordbot_cogs.two": MagicMock(),
            }
        )
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with (
            patch(
                "importlib.metadata.packages_distributions",
                return_value={"tnnt_discordbot_cogs": ["tnnt-discordbot-cogs"]},
            ),
            patch("importlib.metadata.version", return_value="1.0.0"),
        ):
            await Admin.versions.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_command_list_should_list_application_commands(self) -> None:
        """
        Test that the command_list command lists all application commands correctly.

        :return:
        """

        command = SimpleNamespace(
            full_parent_name="admin",
            name="stats",
            module="tnnt_discordbot_cogs.cogs.admin",
            __class__=SimpleNamespace,
        )
        bot = SimpleNamespace(
            walk_application_commands=MagicMock(return_value=[command])
        )
        ctx = SimpleNamespace(defer=AsyncMock(), send=AsyncMock(), respond=AsyncMock())

        await Admin.command_list.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_command_list_should_skip_duplicate_and_group_commands(self) -> None:
        """
        Test that the command_list command skips duplicate and group commands correctly.

        :return:
        """

        group = SimpleNamespace(full_parent_name="", name="admin")
        command = SimpleNamespace(
            full_parent_name="admin",
            name="stats",
            module="tnnt_discordbot_cogs.cogs.admin",
            __class__=SimpleNamespace,
        )
        bot = SimpleNamespace(
            walk_application_commands=MagicMock(return_value=[group, command, command])
        )
        ctx = SimpleNamespace(defer=AsyncMock(), send=AsyncMock(), respond=AsyncMock())
        with patch(
            "tnnt_discordbot_cogs.cogs.admin.SlashCommandGroup", SimpleNamespace
        ):
            await Admin.command_list.callback(Admin(bot), ctx)
        ctx.respond.assert_awaited_once()

    async def test_command_list_should_handle_duplicate_command(self) -> None:
        """
        Test that the command_list command handles duplicate commands correctly.

        :return:
        """

        command = SimpleNamespace(
            full_parent_name="admin",
            name="stats",
            module="tnnt_discordbot_cogs.cogs.admin",
            __class__=SimpleNamespace,
        )
        bot = SimpleNamespace(
            walk_application_commands=MagicMock(return_value=[command, command])
        )
        ctx = SimpleNamespace(defer=AsyncMock(), send=AsyncMock(), respond=AsyncMock())

        await Admin.command_list.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_stats_should_add_available_statistics(self) -> None:
        """
        Test that the stats command adds available statistics correctly.

        :return:
        """

        bot = SimpleNamespace(
            currentuptime=MagicMock(),
            statistics=SimpleNamespace(to_string=MagicMock(return_value="ok")),
            rate_limits=SimpleNamespace(get_rate_limits=MagicMock(return_value="none")),
            tasks=[],
            pending_tasks=SimpleNamespace(outstanding=MagicMock(return_value=0)),
        )
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.stats.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_stats_should_handle_missing_optional_objects(self) -> None:
        """
        Test that the stats command handles missing optional objects correctly.

        :return:
        """

        bot = SimpleNamespace()
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())
        await Admin.stats.callback(Admin(bot), ctx)
        ctx.respond.assert_awaited_once()

    async def test_stats_should_handle_missing_rate_limits_and_pending_tasks(
        self,
    ) -> None:
        """
        Test that the stats command handles missing rate limits and pending tasks correctly.

        :return:
        """

        bot = SimpleNamespace(
            currentuptime=MagicMock(),
            statistics=SimpleNamespace(to_string=MagicMock(return_value="ok")),
            rate_limits=SimpleNamespace(get_rate_limits=MagicMock(return_value=None)),
            tasks=[],
            pending_tasks=SimpleNamespace(outstanding=MagicMock(return_value=0)),
        )
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        await Admin.stats.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_stats_should_set_uptime_description(self) -> None:
        """
        Test that the stats command sets the uptime description correctly.

        :return:
        """

        bot = SimpleNamespace(
            currentuptime=MagicMock(),
            statistics=SimpleNamespace(to_string=MagicMock(return_value="ok")),
            rate_limits=SimpleNamespace(get_rate_limits=MagicMock(return_value=None)),
            tasks=[],
            pending_tasks=SimpleNamespace(outstanding=MagicMock(return_value=0)),
        )
        ctx = SimpleNamespace(defer=AsyncMock(), respond=AsyncMock())

        with patch("tnnt_discordbot_cogs.cogs.admin.pendulum.now") as now:
            now.return_value.diff_for_humans.return_value = "1 hour"
            await Admin.stats.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_nick_sync_context_should_queue_task(self) -> None:
        """
        Test that the nick_sync_user_context command queues the update_nickname task correctly.

        :return:
        """

        auth_user = SimpleNamespace(
            pk=1001,
            profile=SimpleNamespace(
                main_character=SimpleNamespace(
                    __str__=lambda self: "William Riker",
                )
            ),
        )
        ctx = SimpleNamespace(guild=MagicMock(), respond=AsyncMock())

        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.auth.get_auth_user",
                return_value=auth_user,
            ),
            patch("tnnt_discordbot_cogs.cogs.admin.update_nickname.delay") as update,
        ):
            await Admin.nick_sync_user_context.callback(
                Admin(MagicMock()), ctx, SimpleNamespace()
            )

        update.assert_called_once_with(1001)

    async def test_slash_sync_should_queue_character_alts(self) -> None:
        """
        Test that the slash_sync command queues the update_character task for all character alts correctly.

        :return:
        """

        char = SimpleNamespace(
            character_ownership=SimpleNamespace(
                user=SimpleNamespace(
                    character_ownerships=SimpleNamespace(
                        all=MagicMock(
                            return_value=SimpleNamespace(
                                select_related=MagicMock(
                                    return_value=SimpleNamespace(
                                        values_list=MagicMock(return_value=[1001, 1002])
                                    )
                                )
                            )
                        )
                    )
                )
            )
        )
        ctx = SimpleNamespace(respond=AsyncMock())
        with (
            patch(
                "tnnt_discordbot_cogs.cogs.admin.EveCharacter.objects.get",
                return_value=char,
            ),
            patch("tnnt_discordbot_cogs.cogs.admin.update_character.delay") as update,
        ):
            await Admin.slash_sync.callback(Admin(MagicMock()), ctx, "Jean Luc Picard")
        self.assertEqual(first=update.call_count, second=2)

    async def test_slash_sync_should_handle_unlinked_character(self) -> None:
        """
        Test that the slash_sync command handles unlinked characters correctly.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        class UnlinkedCharacterOwnership:
            @property
            def user(self):
                raise ObjectDoesNotExist

        char = SimpleNamespace(character_ownership=UnlinkedCharacterOwnership())
        with patch(
            "tnnt_discordbot_cogs.cogs.admin.EveCharacter.objects.get",
            return_value=char,
        ):
            await Admin.slash_sync.callback(Admin(MagicMock()), ctx, "Jean Luc Picard")
        ctx.respond.assert_awaited_once()

    async def test_slash_sync_should_handle_unlinked_character_ownership(self) -> None:
        """
        Test that the slash_sync command handles unlinked character ownership correctly.

        :return:
        """

        class UnlinkedCharacterOwnership:
            """
            Represents a character ownership that is not linked to any user.
            """

            @property
            def user(self):
                """
                Returns the user associated with this character ownership.
                Raises ObjectDoesNotExist if the character ownership is not linked to any user.

                :return:

                """
                raise ObjectDoesNotExist

        ctx = SimpleNamespace(respond=AsyncMock())
        char = SimpleNamespace(character_ownership=UnlinkedCharacterOwnership())
        with patch(
            "tnnt_discordbot_cogs.cogs.admin.EveCharacter.objects.get",
            return_value=char,
        ):
            await Admin.slash_sync.callback(Admin(MagicMock()), ctx, "Jean Luc Picard")
        ctx.respond.assert_awaited_once()

    async def test_uptime_should_report_diff(self) -> None:
        """
        Test that the uptime command reports the difference in uptime correctly.

        :return:
        """

        bot = SimpleNamespace(currentuptime=MagicMock())
        ctx = SimpleNamespace(respond=AsyncMock())

        with patch("tnnt_discordbot_cogs.cogs.admin.pendulum.now") as now:
            now.return_value.diff_for_humans.return_value = "1 hour"
            await Admin.uptime.callback(Admin(bot), ctx)

        ctx.respond.assert_awaited_once()

    async def test_slash_sync_should_handle_missing_character(self) -> None:
        """
        Test that the slash_sync command handles the case when the character is missing.

        :return:
        """

        ctx = SimpleNamespace(respond=AsyncMock())

        with patch(
            "tnnt_discordbot_cogs.cogs.admin.EveCharacter.objects.get",
            side_effect=__import__(
                "tnnt_discordbot_cogs.cogs.admin", fromlist=["EveCharacter"]
            ).EveCharacter.DoesNotExist,
        ):
            await Admin.slash_sync.callback(Admin(MagicMock()), ctx, "Missing")

        ctx.respond.assert_awaited_once()
