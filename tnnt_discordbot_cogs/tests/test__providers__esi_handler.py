"""
Tests for the ESI handler provider.
"""

# Standard Library
from unittest.mock import MagicMock, patch

# Third Party
from aiopenapi3 import ContentTypeError, RequestError

# Django ESI
from esi.exceptions import HTTPClientError, HTTPNotModified

# Terra Nanotech Discordbot Cogs
from tnnt_discordbot_cogs.providers.esi_handler import ESIHandler
from tnnt_discordbot_cogs.tests.fixtures.test_cases import NoSocketsTestCase


class TestEsiHandlerResult(NoSocketsTestCase):
    """
    Test the ESIHandler.result behavior for different scenarios.
    """

    def test_should_return_operation_result(self) -> None:
        """
        Test that the ESIHandler.result method returns the operation result correctly.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.return_value = {"online": True}

        result = ESIHandler.result(operation=operation)

        self.assertEqual(first=result, second={"online": True})

    def test_should_return_tuple_when_response_requested(self) -> None:
        """
        Test that the ESIHandler.result method returns a tuple when the response is requested.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.return_value = ({"online": True}, MagicMock())

        result = ESIHandler.result(operation=operation, return_response=True)

        self.assertEqual(first=result[0], second={"online": True})
        self.assertIsNotNone(result[1])

    def test_should_handle_not_modified(self) -> None:
        """
        Test that the ESIHandler.result method handles HTTPNotModified exceptions correctly.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.side_effect = HTTPNotModified(status_code=304, headers={})

        self.assertIsNone(ESIHandler.result(operation=operation))

    def test_should_handle_content_type_error(self) -> None:
        """
        Test that the ESIHandler.result method handles ContentTypeError exceptions correctly.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.side_effect = ContentTypeError(
            operation=operation,
            message="bad",
            response=MagicMock(),
            content_type="text/html",
        )

        self.assertIsNone(ESIHandler.result(operation=operation))

    def test_should_handle_http_client_error(self) -> None:
        """
        Test that the ESIHandler.result method handles HTTPClientError exceptions correctly.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.side_effect = HTTPClientError(
            status_code=500, headers={}, data={}
        )

        self.assertIsNone(ESIHandler.result(operation=operation))

    def test_should_handle_request_error(self) -> None:
        """
        Test that the ESIHandler.result method handles RequestError exceptions correctly.

        :return:
        """

        operation = MagicMock()
        operation.operation.operationId = "TestOperation"
        operation.result.side_effect = RequestError(
            operation=operation,
            request=MagicMock(),
            data={},
            parameters={},
        )

        self.assertIsNone(ESIHandler.result(operation=operation))


class TestEsiHandlerOperations(NoSocketsTestCase):
    """
    Test ESI handler operations such as fetching online status, location, and ship information for characters.
    """

    @patch("tnnt_discordbot_cogs.providers.esi_handler.esi")
    @patch.object(ESIHandler, "result", return_value={"online": True})
    def test_should_fetch_online_status(self, mock_result, mock_esi) -> None:
        """
        Test that the ESIHandler.get_characters_character_id_online method fetches the online status correctly.

        :return:
        """

        operation = MagicMock()
        mock_esi.client.Location.GetCharactersCharacterIdOnline.return_value = operation

        result = ESIHandler.get_characters_character_id_online(1001, MagicMock())

        self.assertEqual(first=result, second={"online": True})
        mock_result.assert_called_once_with(operation=operation, use_etag=True)

    @patch("tnnt_discordbot_cogs.providers.esi_handler.esi")
    @patch.object(ESIHandler, "result", return_value={"solar_system_id": 30000142})
    def test_should_fetch_location(self, mock_result, mock_esi) -> None:
        """
        Test that the ESIHandler.get_characters_character_id_location method fetches the location correctly.

        :return:
        """

        operation = MagicMock()
        mock_esi.client.Location.GetCharactersCharacterIdLocation.return_value = (
            operation
        )

        result = ESIHandler.get_characters_character_id_location(1001, MagicMock())

        self.assertEqual(first=result, second={"solar_system_id": 30000142})
        mock_result.assert_called_once_with(operation=operation, use_etag=True)

    @patch("tnnt_discordbot_cogs.providers.esi_handler.esi")
    @patch.object(ESIHandler, "result", return_value={"ship_type_id": 587})
    def test_should_fetch_ship(self, mock_result, mock_esi) -> None:
        """
        Test that the ESIHandler.get_characters_character_id_ship method fetches the ship information correctly.

        :return:
        """

        operation = MagicMock()
        mock_esi.client.Location.GetCharactersCharacterIdShip.return_value = operation

        result = ESIHandler.get_characters_character_id_ship(1001, MagicMock())

        self.assertEqual(first=result, second={"ship_type_id": 587})
        mock_result.assert_called_once_with(operation=operation, use_etag=True)
