"""Tiny link shortener: give a URL, get a short code back."""

from __future__ import annotations

import secrets
from urllib.parse import urlparse

_urls: dict[str, str] = {}

CODE_LEN = 6
MAX_CODE_LEN = 32


def _valid(url: str) -> bool:
    """True if url looks like a real http(s) link."""
    try:
        p = urlparse(url)
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False


def _code_ok(code: str) -> bool:
    """True if code is alphanumeric (plus - / _) and not too long."""
    if not code or len(code) > MAX_CODE_LEN:
        return False
    return all(c.isalnum() or c in "-_" for c in code)


def _new_code() -> str:
    """Generate a random, unused short code."""
    code = secrets.token_urlsafe(CODE_LEN)
    while code in _urls:
        code = secrets.token_urlsafe(CODE_LEN)
    return code


def shorten(url: str, code: str | None = None) -> str | None:
    """Give a link, get a short code back. None if the link is invalid.

    - url:  the full link (http/https).
    - code: optional custom code. None -> random code.
            Returns None if the custom code is invalid or already taken.
    """
    if not _valid(url):
        return None

    if code is not None:
        if not _code_ok(code) or code in _urls:
            return None
    else:
        code = _new_code()

    _urls[code] = url
    return code


def resolve(code: str) -> str | None:
    """Get the original link back from a short code."""
    return _urls.get(code)


def all_links() -> dict[str, str]:
    """Return a copy of all known code -> link mappings."""
    return dict(_urls)


def remove(code: str) -> bool:
    """Delete a short code. True if it existed."""
    return _urls.pop(code, None) is not None
