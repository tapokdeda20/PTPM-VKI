from abc import ABC, abstractmethod


class UserInput(ABC):
    @abstractmethod
    def get_data(self):
        pass


class ExternalSender(ABC):
    @abstractmethod
    def send(self, text):
        pass


class ConsoleInput(UserInput):
    def get_data(self):
        login = input("Введите логин: ")
        password = input("Введите пароль: ")
        confirmation = input("Повторите пароль: ")
        return login, password, confirmation


class EmailSimulation(ExternalSender):
    def send(self, text):
        print("Имитация отправки на сервер:", text)