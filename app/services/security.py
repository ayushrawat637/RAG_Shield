
import hashlib
import secrets

from app.config import HASH_ITERATIONS


def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        HASH_ITERATIONS
    ).hex()

    return salt + ":" + password_hash


def verify_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split(":", 1)

        if not salt or not original_hash:
            return False

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            HASH_ITERATIONS
        ).hex()

        return secrets.compare_digest(new_hash, original_hash)

    except (ValueError, AttributeError, TypeError):
        return False
