"""
Authentication and input validation helpers for PlacementPilot AI.

Uses Python's built-in PBKDF2-HMAC-SHA256 hashing with a random salt
so passwords are never stored in plain text in SQLite.
"""

import hashlib
import hmac
import re
import secrets
from typing import Tuple

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def hash_password(password: str) -> str:
    """Hash a plain-text password with a random 16-byte salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plain-text password against a stored `salt$digest` string."""
    if "$" not in stored_hash:
        return False
    salt, expected_digest = stored_hash.split("$", 1)
    computed_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()
    return hmac.compare_digest(computed_digest, expected_digest)


def is_valid_email(email: str) -> bool:
    """Return True if the email address matches a standard format."""
    return bool(EMAIL_PATTERN.match(email.strip()))


def validate_registration(
    name: str,
    email: str,
    password: str,
    skills: str,
) -> Tuple[bool, str]:
    """
    Validate student registration fields.

    Returns:
        (is_valid, error_message)
    """
    if len(name.strip()) < 2:
        return False, "Please enter your full name (at least 2 characters)."
    if not is_valid_email(email):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not skills.strip():
        return False, "Please list at least one technical skill (e.g., Java, Python, SQL)."
    return True, ""
