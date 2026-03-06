"""
utils.py — Utility helpers for the URL Shortener.

Provides short-code generation and basic URL validation.
"""

import random
import string
from database import code_exists


# Base62 character set (a-z, A-Z, 0-9)
BASE62_CHARS = string.ascii_letters + string.digits


def generate_short_code(length: int = 6) -> str:
    """
    Generate a unique random Base62 short code.

    Keeps generating until a code is found that does not
    already exist in the database.
    """
    while True:
        code = "".join(random.choices(BASE62_CHARS, k=length))
        if not code_exists(code):
            return code


def is_valid_url(url: str) -> bool:
    """Return True if the URL starts with http:// or https://."""
    return isinstance(url, str) and url.startswith(("http://", "https://"))
