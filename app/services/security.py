import hashlib
import secrets


def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return salt + ":" + password_hash

def verify_password(password, stored_hash):
    salt, original_hash = stored_hash.split(":", 1)

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return secrets.compare_digest(new_hash, original_hash)

if __name__ == "__main__":
    stored_hash = hash_password("Admin@123")

    print("Stored hash:", stored_hash)

    print(verify_password("Admin@123", stored_hash))
    print(verify_password("WrongPassword", stored_hash))