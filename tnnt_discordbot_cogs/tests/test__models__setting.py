"""
Tests for the Setting model.
"""

# Standard Library
from unittest.mock import patch

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.models.setting import Setting
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestSetting(NoSocketsTestCase):
    """
    Test the Setting model behavior.
    """

    def test_should_return_setting_string(self) -> None:
        """
        Test that the string representation of the Setting model returns "Settings".

        :return:
        """

        setting = Setting.get_solo()

        self.assertEqual(first=str(setting), second="Settings")

    def test_should_return_valid_setting_value(self) -> None:
        """
        Test that the Setting model returns the correct value for a valid setting key.

        :return:
        """

        setting = Setting.get_solo()
        setting.applicant_role_name = "Applicants"
        setting.save()

        self.assertEqual(
            first=Setting.get_setting(Setting.Field.APPLICANT_ROLE_NAME),
            second="Applicants",
        )

    def test_should_raise_key_error_for_invalid_setting_key(self) -> None:
        """
        Test that the Setting model raises a KeyError for an invalid setting key.

        :return:
        """

        with patch.object(Setting, "get_solo", return_value=Setting()):
            with self.assertRaisesRegex(KeyError, "does not exist"):
                Setting.get_setting("not_a_setting")

    def test_should_define_field_choices(self) -> None:

        self.assertIn(member="applicant_role_name", container=Setting.Field.values)
        self.assertIn(member="honeypot_report_channel", container=Setting.Field.values)
