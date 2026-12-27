"""Cache utilities for API responses."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

_LOGGER = logging.getLogger(__name__)

# API response cache with TTL
_API_CACHE: dict[str, dict[str, Any]] = {}
_CACHE_TTL = 300  # 5 minutes default TTL


def cache_api_response(
    key: str,
    response: Any,
    ttl: float = _CACHE_TTL,
    *,
    expires_at: float | None = None,
) -> None:
    """Cache an API response with TTL or an explicit UTC expiry timestamp.

    Args:
        key: Cache key
        response: Response data to cache (can be dict, list, etc.)
        ttl: Time to live in seconds when ``expires_at`` is omitted
        expires_at: Optional UTC epoch timestamp when the entry expires
    """
    now = datetime.now(UTC).timestamp()
    expiry = expires_at if expires_at is not None else now + ttl
    _API_CACHE[key] = {
        "data": response,
        "expires": expiry,
    }
    _LOGGER.debug("Cached API response for key: %s (TTL: %.1fs)", key, max(0.0, expiry - now))


def get_cached_api_response(key: str) -> Any | None:
    """Get cached API response if valid.

    Args:
        key: Cache key

    Returns:
        Cached response data or None if expired/missing
    """
    if key not in _API_CACHE:
        return None

    cache_entry = _API_CACHE[key]
    if datetime.now(UTC).timestamp() >= cache_entry["expires"]:
        # Cache expired
        del _API_CACHE[key]
        _LOGGER.debug("Cache expired for key: %s", key)
        return None

    _LOGGER.debug("Cache hit for key: %s", key)
    return cache_entry["data"]


def clear_api_cache() -> None:
    """Clear all cached API responses."""
    count = len(_API_CACHE)
    _API_CACHE.clear()
    _LOGGER.debug("Cleared %d cached API responses", count)


def invalidate_api_cache(key: str) -> bool:
    """Remove a cached API response by key if present.

    Args:
        key: Cache key to remove

    Returns:
        True if an entry was removed, False otherwise
    """
    removed = _API_CACHE.pop(key, None) is not None
    if removed:
        _LOGGER.debug("Invalidated cached API response for key: %s", key)
    return removed


def cleanup_expired_cache() -> None:
    """Remove expired entries from cache."""
    current_time = datetime.now(UTC).timestamp()
    expired_keys = [key for key, entry in _API_CACHE.items() if current_time >= entry["expires"]]

    for key in expired_keys:
        del _API_CACHE[key]

    if expired_keys:
        _LOGGER.debug("Cleaned up %d expired cache entries", len(expired_keys))
