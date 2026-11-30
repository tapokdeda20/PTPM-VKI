class Controller:
    def __init__(self, user_input, registration_check, database, external_sender):
        self.user_input = user_input
        self.registration_check = registration_check
        self.database = database
        self.external_sender = external_sender

    def run(self):
        login, password, confirmation = self.user_input.get_data()
        result = self.database.get(login, password, confirmation)

        if result is None:
            result = self.registration_check.validate(login, password, confirmation)
            success, message = result
            self.database.add(login, password, confirmation, success, message)

        success, message = result
        status = "успешно" if success else "ошибка"
        text = f"Регистрация: {status}. Логин: {login}. Сообщение: {message}"
        self.external_sender.send(text)
        return text