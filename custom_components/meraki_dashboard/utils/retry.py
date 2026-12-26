"""Standardized retry logic for Meraki Dashboard integration."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any, TypeVar

from ..utils.error_handling import MerakiConnectionError, MerakiRateLimitError, api_retry

# Type variable for decorated functions
F = TypeVar("F", bound=Callable[..., Any])


class RetryConfig:
    """Configuration for retry behavior."""

    def __init__(
        self,
        max_attempts: int = 3,
        backoff_factor: float = 1.5,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exceptions: list[type[Exception]] | None = None,
    ) -> None:
        """Initialize retry configuration.

        Args:
            max_attempts: Maximum number of retry attempts.
            backoff_factor: Multiplier for delay between retries.
            base_delay: Base delay in seconds between retries.
            max_delay: Maximum delay between retries.
            exceptions: List of exception types to retry on.
        """
        self.max_attempts = max_attempts
        self.backoff_factor = backoff_factor
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exceptions = exceptions or [
            MerakiConnectionError,
            MerakiRateLimitError,
            asyncio.TimeoutError,
        ]


# Pre-configured retry strategies for different operation types
class RetryStrategies:
    """Pre-configured retry strategies for common operation types."""

    # Critical setup operations - more attempts, longer delays
    SETUP = RetryConfig(
        max_attempts=5,
        backoff_factor=2.0,
        base_delay=2.0,
        max_delay=120.0,
    )

    # Discovery operations - moderate retry with faster backoff
    DISCOVERY = RetryConfig(
        max_attempts=3,
        backoff_factor=1.5,
        base_delay=1.0,
        max_delay=30.0,
    )

    # Real-time data fetches - fewer attempts, shorter delays
    REALTIME_DATA = RetryConfig(
        max_attempts=2,
        backoff_factor=1.2,
        base_delay=0.5,
        max_delay=5.0,
    )

    # Static data fetches (licenses, organization info) - standard retry
    STATIC_DATA = RetryConfig(
        max_attempts=3,
        backoff_factor=1.5,
        base_delay=1.0,
        max_delay=60.0,
    )

    # Configuration validation - quick retry for user experience
    CONFIG_VALIDATION = RetryConfig(
        max_attempts=2,
        backoff_factor=1.0,
        base_delay=0.5,
        max_delay=2.0,
    )

    # Default strategy
    DEFAULT = RetryConfig()


def retry_on_api_error(config: RetryConfig | None = None) -> Callable[[F], F]:
    """Decorator for retrying API operations with configurable strategy.

    This is a wrapper around the existing api_retry decorator that provides
    a more convenient interface with pre-configured retry strategies.

    Args:
        config: Retry configuration. If None, uses default configuration.

    Returns:
        Decorated function with retry logic.

    Examples:
        >>> @retry_on_api_error(RetryStrategies.SETUP)
        >>> async def setup_api():
        >>>     # Critical setup operation
        >>>     pass

        >>> @retry_on_api_error()  # Uses default
        >>> async def fetch_data():
        >>>     # Standard data fetch
        >>>     pass
    """
    if config is None:
        config = RetryStrategies.DEFAULT

    return api_retry(
        max_attempts=config.max_attempts,
        backoff_factor=config.backoff_factor,
        base_delay=config.base_delay,
        max_delay=config.max_delay,
        retry_on=tuple(config.exceptions),
    )


def with_standard_retries(operation_type: str = "default") -> Callable[[F], F]:
    """Decorator that applies standard retry logic based on operation type.

    Args:
        operation_type: Type of operation. Valid values:
            - "setup": Critical setup operations
            - "discovery": Device/network discovery
            - "realtime": Real-time data fetches
            - "static": Static data fetches
            - "config": Configuration validation
            - "default": Standard operations

    Returns:
        Decorated function with appropriate retry logic.

    Examples:
        >>> @with_standard_retries("setup")
        >>> async def async_setup():
        >>>     # Will use SETUP retry strategy
        >>>     pass
    """
    strategies = {
        "setup": RetryStrategies.SETUP,
        "discovery": RetryStrategies.DISCOVERY,
        "realtime": RetryStrategies.REALTIME_DATA,
        "static": RetryStrategies.STATIC_DATA,
        "config": RetryStrategies.CONFIG_VALIDATION,
        "default": RetryStrategies.DEFAULT,
    }

    config = strategies.get(operation_type, RetryStrategies.DEFAULT)
    return retry_on_api_error(config)
