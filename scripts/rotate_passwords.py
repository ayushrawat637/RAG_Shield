
from getpass import getpass

from app.services.database import update_password

USERS = [
    "admin1",
    "hr1",
    "employee1",
    "admin2",
    "hr2",
    "employee2",
]


def main():
    for username in USERS:
        print(f"\nUpdating password for {username}")

        while True:
            password = getpass("Enter new password: ")

            if len(password) < 12:
                print("Minimum 12 characters required.")
                continue

            confirm = getpass("Confirm new password: ")

            if password != confirm:
                print("Passwords do not match.")
                continue

            break

        if update_password(username, password):
            print(f"Password updated for {username}")
        else:
            print(f"User {username} not found.")

    print("\nPassword rotation process completed!")


if __name__ == "__main__":
    main()
