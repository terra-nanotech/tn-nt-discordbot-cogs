"""
Tests for the Permission meta model.
"""

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.models.permission import Permission
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestPermission(NoSocketsTestCase):
    """
    Test the Permission meta model.
    """

    def test_should_define_lookup_and_locate_permissions(self) -> None:
        """
        Test that the Permission meta model defines the expected custom permissions.

        :return:
        """

        options = Permission._meta.permissions

        self.assertIn(
            member=("locate", "Can run the `/locate` command"), container=options
        )
        self.assertIn(
            member=("lookup", "Can run the `/lookup` command"), container=options
        )

    def test_should_be_unmanaged(self) -> None:
        """
        Test that the Permission meta model is unmanaged and has no default permissions.

        :return:
        """

        self.assertFalse(expr=Permission._meta.managed)
        self.assertEqual(first=Permission._meta.default_permissions, second=())
