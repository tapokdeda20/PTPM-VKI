import unittest
import sys
import os


from unittest.mock import patch
# Добавляем путь к корню проекта для импорта пакета src.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.validator import validate_login, validate_password, validate_registration, mask_password


class TestValidatorModule(unittest.TestCase):

    # --- Тесты для mask_password ---

    def test_mask_password_valid_string(self):
        """Проверка хеширования корректного пароля"""
        result = mask_password("Secret123!")
        self.assertTrue(result.startswith("SHA256:"))
        self.assertEqual(len(result), 23)  # "SHA256:" (7 символов) + 16 символов хеша

    def test_mask_password_empty_or_none(self):
        """Проверка обработки пустой строки и None"""
        self.assertEqual(mask_password(""), "[EMPTY]")
        self.assertEqual(mask_password(None), "[EMPTY]")

    # --- Тесты для validate_login ---

    def test_validate_login_valid_plain(self):
        """Корректный обычный логин (латиница, цифры, _)"""
        self.assertIsNone(validate_login("user_123"))

    def test_validate_login_valid_phone(self):
        """Корректный логин в формате телефона"""
        self.assertIsNone(validate_login("+7-999-123-4567"))

    def test_validate_login_valid_email(self):
        """Корректный логин в формате email"""
        self.assertIsNone(validate_login("ivan.petrov@mail.ru"))

    def test_validate_login_blacklisted_plain(self):
        """Обычный логин из чёрного списка должен отвергаться"""
        self.assertEqual(validate_login("admin"), "Логин находится в чёрном списке")

    def test_validate_login_blacklisted_email(self):
        """Email с именем из чёрного списка должен отвергаться"""
        self.assertEqual(validate_login("root@gmail.com"), "Логин находится в чёрном списке")

    def test_validate_login_invalid_phone_format(self):
        """Неверный формат телефона (мало цифр)"""
        self.assertEqual(validate_login("+7-999-123-456"), "Неверный формат телефона (ожидается +x-xxx-xxx-xxxx)")

    # --- Тесты для validate_password ---

    def test_validate_password_valid(self):
        """Корректный пароль, удовлетворяющий всем требованиям"""
        self.assertIsNone(validate_password("Пароль123!", "Пароль123!"))

    def test_validate_password_too_short(self):
        """Пароль короче 7 символов"""
        self.assertEqual(validate_password("Пар1!", "Пар1!"), "Пароль должен содержать минимум 7 символов")

    def test_validate_password_no_uppercase_cyrillic(self):
        """Проверка точности сообщения об ошибке: требуется именно КИРИЛЛИЧЕСКАЯ заглавная буква"""
        # Этот тест упадет на старой версии кода и пройдет на новой
        self.assertEqual(
            validate_password("пароль123!", "пароль123!"),
            "Пароль должен содержать хотя бы одну заглавную кириллическую букву"
        )

    def test_validate_password_mismatch(self):
        """Пароль и подтверждение не совпадают"""
        self.assertEqual(validate_password("Пароль123!", "Пароль124!"), "Пароль и подтверждение не совпадают")

    # --- Тесты для validate_registration (интеграционные) ---

    def test_validate_registration_success(self):
        """Успешная регистрация с корректными данными"""
        success, msg = validate_registration("test_user", "Пароль123!", "Пароль123!")
        self.assertTrue(success)
        self.assertEqual(msg, "")

    def test_validate_registration_fails_on_login(self):
        """Регистрация должна падать, если логин невалиден"""
        success, msg = validate_registration("admin", "Пароль123!", "Пароль123!")
        self.assertFalse(success)
        self.assertEqual(msg, "Логин находится в чёрном списке")





    def test_login(self):
        self.assertEqual(validate_login("Admin@mail.com"),
    "Логин находится в чёрном списке")


    def test_invalid_login_cases(self):
        cases = [
            ("", "Логин не может быть пустым"),
            ("ivan@", "Неверный формат email"),
            ("ivan", "Логин должен содержать минимум 5 символов"),
            ("иван123", "Логин может содержать только латиницу, цифры и _"),
        ]

        for login, expected in cases:
            with self.subTest(login=login):
                self.assertEqual(validate_login(login), expected)

    def test_invalid_password_cases(self):
        cases = [
            (
                "Password123!",
                "Пароль может содержать только кириллицу, цифры и спецсимволы",
            ),
            (
                "ПАРОЛЬ123!",
                "Пароль должен содержать хотя бы одну строчную букву",
            ),
            ("Пароль!!", "Пароль должен содержать хотя бы одну цифру"),
            ("Пароль123", "Пароль должен содержать хотя бы один спецсимвол"),
        ]

        for password, expected in cases:
            with self.subTest(password=password):
                result = validate_password(password, password)
                self.assertEqual(result, expected)

    def test_registration_returns_password_error(self):
        with self.assertLogs(level="ERROR"):
            result = validate_registration("ivan_123", "Пар1!", "Пар1!")

        self.assertEqual(
            result,
            (False, "Пароль должен содержать минимум 7 символов"),
        )

    def test_registration_handles_unexpected_error(self):
        with patch("src.validator.validate_login", side_effect=RuntimeError):
            with self.assertLogs(level="ERROR"):
                result = validate_registration(
                    "ivan_123", "Пароль123!", "Пароль123!"
                )

        self.assertEqual(result, (False, "Внутренняя ошибка валидации"))


if __name__ == '__main__':
    unittest.main()
