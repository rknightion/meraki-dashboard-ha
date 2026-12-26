"""Tests for retry logic utilities."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock

import pytest

from custom_components.meraki_dashboard.utils.error_handling import (
    MerakiConnectionError,
    MerakiRateLimitError,
)
from custom_components.meraki_dashboard.utils.retry import (
    RetryConfig,
    RetryStrategies,
    retry_on_api_error,
    with_standard_retries,
)


class TestRetryConfig:
    """Tests for RetryConfig class."""

    def test_default_config(self):
        """Test default configuration values."""
        config = RetryConfig()
        assert config.max_attempts == 3
        assert config.backoff_factor == 1.5
        assert config.base_delay == 1.0
        assert config.max_delay == 60.0
        assert MerakiConnectionError in config.exceptions
        assert MerakiRateLimitError in config.exceptions
        assert asyncio.TimeoutError in config.exceptions

    def test_custom_config(self):
        """Test custom configuration values."""
        config = RetryConfig(
            max_attempts=5,
            backoff_factor=2.0,
            base_delay=0.5,
            max_delay=30.0,
            exceptions=[ValueError, TypeError],
        )
        assert config.max_attempts == 5
        assert config.backoff_factor == 2.0
        assert config.base_delay == 0.5
        assert config.max_delay == 30.0
        assert config.exceptions == [ValueError, TypeError]


class TestRetryStrategies:
    """Tests for pre-configured retry strategies."""

    def test_setup_strategy(self):
        """Test setup strategy configuration."""
        config = RetryStrategies.SETUP
        assert config.max_attempts == 5
        assert config.backoff_factor == 2.0
        assert config.base_delay == 2.0
        assert config.max_delay == 120.0

    def test_discovery_strategy(self):
        """Test discovery strategy configuration."""
        config = RetryStrategies.DISCOVERY
        assert config.max_attempts == 3
        assert config.backoff_factor == 1.5
        assert config.base_delay == 1.0
        assert config.max_delay == 30.0

    def test_realtime_data_strategy(self):
        """Test realtime data strategy configuration."""
        config = RetryStrategies.REALTIME_DATA
        assert config.max_attempts == 2
        assert config.backoff_factor == 1.2
        assert config.base_delay == 0.5
        assert config.max_delay == 5.0

    def test_static_data_strategy(self):
        """Test static data strategy configuration."""
        config = RetryStrategies.STATIC_DATA
        assert config.max_attempts == 3
        assert config.backoff_factor == 1.5
        assert config.base_delay == 1.0
        assert config.max_delay == 60.0

    def test_config_validation_strategy(self):
        """Test config validation strategy configuration."""
        config = RetryStrategies.CONFIG_VALIDATION
        assert config.max_attempts == 2
        assert config.backoff_factor == 1.0
        assert config.base_delay == 0.5
        assert config.max_delay == 2.0

    def test_default_strategy(self):
        """Test default strategy configuration."""
        config = RetryStrategies.DEFAULT
        assert config.max_attempts == 3
        assert config.backoff_factor == 1.5
        assert config.base_delay == 1.0
        assert config.max_delay == 60.0


class TestRetryDecorators:
    """Tests for retry decorators."""

    @pytest.mark.asyncio
    async def test_retry_on_api_error_success(self):
        """Test retry_on_api_error decorator with successful call."""
        mock_func = AsyncMock(return_value="success")

        @retry_on_api_error(RetryStrategies.DEFAULT)
        async def test_func():
            return await mock_func()

        result = await test_func()
        assert result == "success"
        mock_func.assert_called_once()

    @pytest.mark.asyncio
    async def test_retry_on_api_error_with_retries(self):
        """Test retry_on_api_error decorator with retries."""
        mock_func = AsyncMock(
            side_effect=[
                MerakiConnectionError("Failed"),
                MerakiConnectionError("Failed again"),
                "success",
            ]
        )

        @retry_on_api_error(
            RetryConfig(
                max_attempts=3,
                base_delay=0.01,  # Short delay for testing
            )
        )
        async def test_func():
            return await mock_func()

        result = await test_func()
        assert result == "success"
        assert mock_func.call_count == 3

    @pytest.mark.asyncio
    async def test_retry_on_api_error_max_attempts_exceeded(self):
        """Test retry_on_api_error decorator when max attempts exceeded."""
        mock_func = AsyncMock(side_effect=MerakiConnectionError("Failed"))

        @retry_on_api_error(
            RetryConfig(
                max_attempts=2,
                base_delay=0.01,  # Short delay for testing
            )
        )
        async def test_func():
            return await mock_func()

        with pytest.raises(MerakiConnectionError):
            await test_func()

        assert mock_func.call_count == 2

    @pytest.mark.asyncio
    async def test_with_standard_retries_decorator(self):
        """Test with_standard_retries decorator."""
        mock_func = AsyncMock(return_value="success")

        @with_standard_retries("setup")
        async def test_func():
            return await mock_func()

        result = await test_func()
        assert result == "success"
        mock_func.assert_called_once()
