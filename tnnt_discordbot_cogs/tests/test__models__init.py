"""
Tests for the models package exports.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.models import permission, setting
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestModelsPackage(NoSocketsTestCase):
    """
    Test the models package exports.
    """

    def test_should_import_permission_and_setting_modules(self) -> None:
        """
        Test that the permission and setting modules are correctly imported from the models package.

        :return:
        """

        self.assertTrue(expr=permission.Permission)
        self.assertTrue(expr=setting.Setting)
