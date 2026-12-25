import hashlib
import hmac
import os
from itsdangerous import BadSignature, URLSafeSerializer

from app.config import SECRET_KEY

_serializer = URLSafeSerializer(SECRET_KEY, salt="session-auth")


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, hex_digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return hmac.compare_digest(dk.hex(), hex_digest)


def create_session_token(user_id: int) -> str:
    return _serializer.dumps({"user_id": user_id})


def decode_session_token(token: str) -> int | None:
    try:
        data = _serializer.loads(token)
        user_id = data.get("user_id")
        return int(user_id) if user_id is not None else None
    except (BadSignature, ValueError, TypeError):
        return None
