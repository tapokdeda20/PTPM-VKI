import sys
import os
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.controller import Controller
from src.database import RegistrationDatabase
from src.registration import RegistrationCheck
from src.services import ConsoleInput, EmailSimulation, UserInput, ExternalSender


class TestRegistrationIntegration(unittest.TestCase):
    def setUp(self):
        # Отдельная база в памяти для каждого теста.
        self.database = RegistrationDatabase(":memory:")
        self.user_input = Mock(spec=UserInput)
        self.sender = Mock(spec=ExternalSender)
        self.validation_function = Mock(return_value=(True, ""))
        self.registration = RegistrationCheck(self.validation_function)
        self.controller = Controller(self.user_input, self.registration, self.database, self.sender)

    def tearDown(self):
        self.database.close()

    def test_new_registration_is_saved_and_sent(self):
        self.user_input.get_data.return_value = ("ivan", "Пароль123!", "Пароль123!")
        text = self.controller.run()
        self.assertIn("успешно", text)
        self.assertEqual(self.database.get("ivan", "Пароль123!", "Пароль123!"), (True, ""))
        self.sender.send.assert_called_once_with(text)
        self.validation_function.assert_called_once()

    def test_existing_registration_is_taken_from_database(self):
        self.database.add("ivan", "Пароль123!", "Пароль123!", True, "")
        self.user_input.get_data.return_value = ("ivan", "Пароль123!", "Пароль123!")
        text = self.controller.run()
        self.assertIn("успешно", text)
        self.validation_function.assert_not_called()
        self.sender.send.assert_called_once_with(text)

    def test_invalid_registration_is_saved_and_sent(self):
        self.validation_function.return_value = (False, "Логин находится в чёрном списке")
        self.user_input.get_data.return_value = ("admin", "Пароль123!", "Пароль123!")
        text = self.controller.run()
        self.assertIn("ошибка", text)
        self.assertIn("чёрном списке", text)
        self.assertEqual(self.database.get("admin", "Пароль123!", "Пароль123!"),
                         (False, "Логин находится в чёрном списке"))
        self.sender.send.assert_called_once_with(text)

    def test_different_confirmation_creates_new_record(self):
        self.database.add("ivan", "Пароль123!", "Пароль123!", True, "")
        self.user_input.get_data.return_value = ("ivan", "Пароль123!", "Пароль124!")
        self.validation_function.return_value = (False, "Пароль и подтверждение не совпадают")
        text = self.controller.run()
        self.assertIn("ошибка", text)
        self.assertEqual(self.database.get("ivan", "Пароль123!", "Пароль124!"),
                         (False, "Пароль и подтверждение не совпадают"))
        self.validation_function.assert_called_once()


class TestServices(unittest.TestCase):
    def test_database_add_get_delete(self):
        database = RegistrationDatabase(":memory:")
        try:
            self.assertIsNone(database.get("user", "pass", "pass"))
            database.add("user", "pass", "pass", True, "")
            self.assertEqual(database.get("user", "pass", "pass"), (True, ""))
            self.assertEqual(database.delete("user", "pass", "pass"), 1)
            self.assertEqual(database.delete("user", "pass", "pass"), 0)
            self.assertIsNone(database.get("user", "pass", "pass"))
        finally:
            database.close()

    @patch("builtins.input", side_effect=["ivan", "Пароль123!", "Пароль123!"])
    def test_console_input_with_stub(self, mocked_input):
        result = ConsoleInput().get_data()
        self.assertEqual(result, ("ivan", "Пароль123!", "Пароль123!"))
        self.assertEqual(mocked_input.call_count, 3)

    @patch("builtins.print")
    def test_email_simulation_with_stub(self, mocked_print):
        EmailSimulation().send("Готово")
        mocked_print.assert_called_once_with("Имитация отправки на сервер:", "Готово")

    def test_registration_check_calls_lab1_function(self):
        old_method = Mock(return_value=(True, ""))
        checker = RegistrationCheck(old_method)
        result = checker.validate("ivan", "Пароль123!", "Пароль123!")
        self.assertEqual(result, (True, ""))
        old_method.assert_called_once_with("ivan", "Пароль123!", "Пароль123!")


if __name__ == "__main__":
    unittest.main()