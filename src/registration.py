class RegistrationCheck:
    """Вызывает готовую функцию регистрации из первой лабораторной."""

    def __init__(self, validate_function):
        self.validate_function = validate_function

    def validate(self, login, password, confirmation):
        return self.validate_function(login, password, confirmation)