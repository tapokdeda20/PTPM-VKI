from src.controller import Controller
from src.database import RegistrationDatabase
from src.registration import RegistrationCheck
from src.services import ConsoleInput, EmailSimulation


def main(database_path="registrations.db"):

    from src.validator import validate_registration

    database = RegistrationDatabase(database_path)
    try:
        controller = Controller(
            ConsoleInput(),
            RegistrationCheck(validate_registration),
            database,
            EmailSimulation()
        )
        result = controller.run()
        print(result)
    finally:
        database.close()


if __name__ == "__main__":
    main()