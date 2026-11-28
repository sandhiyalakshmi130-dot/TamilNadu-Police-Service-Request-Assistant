from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import jwt
from app.core.config import settings

try:
    from pwdlib import PasswordHash
    password_hash = PasswordHash.recommended()
    HAS_PWDLIB = True
except Exception:
    password_hash = None
    HAS_PWDLIB = False


def hash_password(password: str) -> str:
    if HAS_PWDLIB and password_hash is not None:
        return password_hash.hash(password)
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if hashed_password.startswith("pbkdf2_sha256$"):
        try:
            _, salt, digest = hashed_password.split("$", 2)
            candidate = hashlib.pbkdf2_hmac(
                "sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), 100_000
            ).hex()
            return secrets.compare_digest(candidate, digest)
        except Exception:
            return False
    if HAS_PWDLIB and password_hash is not None:
        try:
            return password_hash.verify(plain_password, hashed_password)
        except Exception:
            return False
    return False


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm]
    )
