"""
Tests for Django admin configuration.
"""

# Django
from django.contrib import admin

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.admin import SettingAdmin
from tnnt_discordbot_cogs.models.setting import Setting
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestSettingAdmin(NoSocketsTestCase):
    """
    Test the Django admin configuration for the Setting model.
    """

    def test_should_register_setting_with_admin(self) -> None:
        """
        Test that the Setting model is registered with the Django admin site.

        :return:
        """

        self.assertIs(admin.site._registry.get(Setting).__class__, SettingAdmin)

    def test_should_define_fieldsets_and_filter_horizontal(self) -> None:
        """
        Test that the fieldsets and filter_horizontal attributes are defined correctly for the SettingAdmin class.

        :return:
        """

        setting_admin = SettingAdmin(model=Setting, admin_site=admin.site)

        field_names = [
            name
            for _title, options in setting_admin.fieldsets
            for name in options["fields"]
        ]

        self.assertIn(member="admin_god_group", container=field_names)
        self.assertIn(member="honeypot_report_channel", container=field_names)
        self.assertCountEqual(
            first=setting_admin.filter_horizontal,
            second=[
                "admin_gods",
                "honeypot_channels",
                "locate_channels",
                "lookup_channels",
            ],
        )
