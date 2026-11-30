import unittest
from unittest.mock import Mock

from src.controller import Controller
from src.database import RegistrationDatabase
from src.registration import RegistrationCheck
from src.services import ExternalSender, UserInput
from src.validator import validate_registration


class TestRealValidatorIntegration(unittest.TestCase):
    def setUp(self):
        self.database = RegistrationDatabase(":memory:")
        self.user_input = Mock(spec=UserInput)
        self.sender = Mock(spec=ExternalSender)
        self.controller = Controller(
            self.user_input,
            RegistrationCheck(validate_registration),
            self.database,
            self.sender,
        )

    def tearDown(self):
        self.database.close()

    def test_valid_registration_is_saved_in_database(self):
        self.user_input.get_data.return_value = (
            "ivan_123", "Пароль123!", "Пароль123!"
        )

        result = self.controller.run()

        self.assertIn("успешно", result)
        self.assertEqual(
            self.database.get("ivan_123", "Пароль123!", "Пароль123!"),
            (True, ""),
        )
        self.sender.send.assert_called_once_with(result)

    def test_blacklisted_email_is_saved_as_error(self):
        self.user_input.get_data.return_value = (
            "Admin@mail.com", "Пароль123!", "Пароль123!"
        )

        result = self.controller.run()

        self.assertIn("ошибка", result)
        self.assertEqual(
            self.database.get("Admin@mail.com", "Пароль123!", "Пароль123!"),
            (False, "Логин находится в чёрном списке"),
        )
        self.sender.send.assert_called_once_with(result)


if __name__ == "__main__":
    unittest.main()