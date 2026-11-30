
import hashlib
import secrets
import hmac


def hash_password(password):
    salt = secrets.token_hex(16)

    hasil = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    )

    return salt + ":" + hasil.hex()


def verify_password(password, password_hash):
    try:
        salt, hash_asli = password_hash.split(":")

        hasil = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        )

        return hmac.compare_digest(
            hasil.hex(),
            hash_asli
        )

    except (ValueError, AttributeError):
        return False