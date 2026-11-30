import sqlite3


class RegistrationDatabase:
    def __init__(self, path="registrations.db"):
        self.connection = sqlite3.connect(path)
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                login TEXT NOT NULL,
                password TEXT NOT NULL,
                confirmation TEXT NOT NULL,
                success INTEGER NOT NULL,
                message TEXT NOT NULL,
                PRIMARY KEY (login, password, confirmation)
            )
        """)
        self.connection.commit()

    def get(self, login, password, confirmation):
        cursor = self.connection.execute(
            """SELECT success, message FROM registrations
               WHERE login = ? AND password = ? AND confirmation = ?""",
            (login, password, confirmation)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return bool(row[0]), row[1]

    def add(self, login, password, confirmation, success, message):
        self.connection.execute(
            """INSERT INTO registrations
               (login, password, confirmation, success, message)
               VALUES (?, ?, ?, ?, ?)""",
            (login, password, confirmation, int(success), message)
        )
        self.connection.commit()

    def delete(self, login, password, confirmation):
        cursor = self.connection.execute(
            """DELETE FROM registrations
               WHERE login = ? AND password = ? AND confirmation = ?""",
            (login, password, confirmation)
        )
        self.connection.commit()
        return cursor.rowcount

    def close(self):
        self.connection.close()