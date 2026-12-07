import os
import runpy
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import main as app
from src.database import RegistrationDatabase


class TestMain(unittest.TestCase):
    def test_main_connects_all_parts_with_stubs(self):
        # Имитируем функцию из ЛР1.
        fake_module = types.ModuleType("src.validator")
        fake_module.validate_registration = Mock(return_value=(True, ""))

        with tempfile.TemporaryDirectory() as folder:
            database_path = os.path.join(folder, "test.db")
            with patch.dict(sys.modules, {"src.validator": fake_module}), \
                 patch("builtins.input", side_effect=["ivan", "Пароль123!", "Пароль123!"]), \
                 patch("builtins.print") as mocked_print:
                app.main(database_path)

            fake_module.validate_registration.assert_called_once_with(
                "ivan", "Пароль123!", "Пароль123!"
            )
            self.assertEqual(mocked_print.call_count, 2)
            connection = sqlite3.connect(database_path)
            try:
                count = connection.execute("SELECT COUNT(*) FROM registrations").fetchone()[0]
                self.assertEqual(count, 1)
            finally:
                connection.close()


    def test_main_runs_as_script(self):
        with tempfile.TemporaryDirectory() as folder:
            database_path = os.path.join(folder, "test.db")
            database = RegistrationDatabase(database_path)

            try:
                with patch("src.database.RegistrationDatabase", return_value=database), \
                     patch("builtins.input", side_effect=[
                         "ivan_123", "Пароль123!", "Пароль123!"
                     ]), \
                     patch("builtins.print") as mocked_print:
                    runpy.run_module("main", run_name="__main__")

                mocked_print.assert_any_call(
                    "Регистрация: успешно. Логин: ivan_123. Сообщение: "
                )

                connection = sqlite3.connect(database_path)
                try:
                    row = connection.execute(
                        "SELECT login, success FROM registrations"
                    ).fetchone()
                    self.assertEqual(row, ("ivan_123", 1))
                finally:
                    connection.close()
            finally:
                database.close()


if __name__ == "__main__":
    unittest.main()
