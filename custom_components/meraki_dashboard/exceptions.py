"""Enhanced exception classes for better debugging and logging.

This module provides exception classes that capture additional context
to make debugging easier, especially for component debug monitoring.
"""

from __future__ import annotations

import logging
from typing import Any

_LOGGER = logging.getLogger(__name__)


class MerakiError(Exception):
    """Base exception class with debug context support.

    Provides enhanced logging and context capture for better debugging
    during development and troubleshooting.
    """

    def __init__(self, message: str, **context: Any) -> None:
        """Initialize error with message and context.

        Args:
            message: Human-readable error message
            **context: Additional context information for debugging
        """
        super().__init__(message)
        self.message = message
        self.context = context

        # Log the error with context for debug monitoring
        self._log_error()

    def __str__(self) -> str:
        """Return formatted error message with context."""
        if not self.context:
            return self.message

        # Sanitize sensitive data for display
        safe_context = {}
        for key, value in self.context.items():
            if key.lower() in ("api_key", "password", "token", "secret"):
                safe_context[key] = "***REDACTED***"
            elif isinstance(value, str) and len(value) > 100:
                safe_context[key] = f"{value[:97]}..."
            else:
                safe_context[key] = value

        context_str = ", ".join(f"{k}={v}" for k, v in safe_context.items())
        return f"{self.message} (Context: {context_str})"

    def _log_error(self) -> None:
        """Log error with full context for debugging."""
        # Always log at DEBUG level for component debug monitoring
        if self.context:
            _LOGGER.debug(
                "MerakiError: %s | Context: %s",
                self.message,
                self.context,
                exc_info=True,  # noqa: LOG014 - Include the caller's active exception, if any.
            )
        else:
            _LOGGER.debug(
                "MerakiError: %s",
                self.message,
                exc_info=True,  # noqa: LOG014 - Include the caller's active exception, if any.
            )


class APIError(MerakiError):
    """API-related errors with request/response context."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        request_url: str | None = None,
        response_data: dict[str, Any] | None = None,
        **context: Any,
    ) -> None:
        """Initialize API error with request/response details."""
        super().__init__(
            message,
            status_code=status_code,
            request_url=request_url,
            response_data=response_data,
            **context,
        )
        self.status_code = status_code


class ConfigurationError(MerakiError):
    """Configuration-related errors."""

    def __init__(
        self,
        message: str,
        config_key: str | None = None,
        config_value: Any = None,
        **context: Any,
    ) -> None:
        """Initialize configuration error."""
        # Sanitize sensitive configuration values
        safe_value = config_value
        if config_key and config_key.lower() in (
            "api_key",
            "password",
            "token",
            "secret",
        ):
            safe_value = "***REDACTED***"

        super().__init__(message, config_key=config_key, config_value=safe_value, **context)


# Legacy compatibility - keep these for backward compatibility
class MerakiApiError(APIError):
    """Legacy alias for APIError."""


class MerakiConnectionError(APIError):
    """Legacy alias for connection-related APIError."""

    def __init__(self, message: str = "Failed to connect to Meraki API") -> None:
        """Initialize connection error."""
        super().__init__(message)


class MerakiAuthenticationError(APIError):
    """Legacy alias for authentication-related APIError."""

    def __init__(self, message: str = "Authentication failed for Meraki API") -> None:
        """Initialize authentication error."""
        super().__init__(message, status_code=401)


class MerakiRateLimitError(APIError):
    """Legacy alias for rate limit APIError."""

    def __init__(
        self, message: str = "API rate limit exceeded", retry_after: int | None = None
    ) -> None:
        """Initialize rate limit error."""
        super().__init__(message, status_code=429, retry_after=retry_after)
        self.retry_after = retry_after
