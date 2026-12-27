"""Tests for the bounded 429 retry and rate-limiter budget (Lane C, Task C2)."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

import pytest
from meraki.exceptions import APIError

from custom_components.meraki_dashboard.utils.rate_limiter import MerakiRateLimiter


def make_meraki_429(retry_after: str | None = "60") -> APIError:
    """Build a meraki ``APIError`` shaped like a 429 rate-limit response."""
    response_mock = MagicMock()
    response_mock.status_code = 429
    headers = {}
    if retry_after is not None:
        headers["Retry-After"] = retry_after
    response_mock.headers = headers
    metadata = {"tags": ["429 Too Many Requests"], "operation": "test_operation"}
    error = APIError(metadata=metadata, response=response_mock)
    error.status = 429
    return error


@pytest.mark.asyncio
async def test_429_retried_once_then_succeeds(org_hub_factory, monkeypatch):
    """A single 429 is retried exactly once and then the success value returns."""
    hub = await org_hub_factory()

    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    monkeypatch.setattr(
        "custom_components.meraki_dashboard.hubs.organization.asyncio.sleep",
        fake_sleep,
    )

    calls = {"n": 0}

    async def flaky():
        calls["n"] += 1
        if calls["n"] == 1:
            raise make_meraki_429()
        return ["ok"]

    result = await hub._api_call_with_retry(flaky, max_retries=1, cap_seconds=2)

    assert result == ["ok"]
    assert calls["n"] == 2
    # Retry-After header was 60 but must be capped at cap_seconds.
    assert slept == [2]


@pytest.mark.asyncio
async def test_429_exhausted_raises(org_hub_factory, monkeypatch):
    """After retries are exhausted, the 429 propagates (no silent value)."""
    hub = await org_hub_factory()

    async def fake_sleep(seconds: float) -> None:
        return None

    monkeypatch.setattr(
        "custom_components.meraki_dashboard.hubs.organization.asyncio.sleep",
        fake_sleep,
    )

    async def always_429():
        raise make_meraki_429(retry_after=None)

    with pytest.raises(APIError):
        await hub._api_call_with_retry(always_429, max_retries=1, cap_seconds=2)


@pytest.mark.asyncio
async def test_non_429_not_retried(org_hub_factory, monkeypatch):
    """A non-429 API error is not retried."""
    hub = await org_hub_factory()

    async def fake_sleep(seconds: float) -> None:
        return None

    monkeypatch.setattr(
        "custom_components.meraki_dashboard.hubs.organization.asyncio.sleep",
        fake_sleep,
    )

    calls = {"n": 0}

    async def boom():
        calls["n"] += 1
        response_mock = MagicMock()
        response_mock.status_code = 500
        response_mock.headers = {}
        err = APIError(metadata={"tags": ["500"], "operation": "op"}, response=response_mock)
        err.status = 500
        raise err

    with pytest.raises(APIError):
        await hub._api_call_with_retry(boom, max_retries=1, cap_seconds=2)
    assert calls["n"] == 1


def test_budget_fraction_reduces_effective_rate():
    """budget_fraction scales max_calls_per_second by ~80%, floored at 1."""
    limiter = MerakiRateLimiter(
        max_calls_per_second=10,
        max_concurrent=5,
        budget_fraction=0.8,
    )
    assert limiter._max_calls_per_second == 8


def test_budget_fraction_floor_is_one():
    """A tiny budget still leaves at least one call per second."""
    limiter = MerakiRateLimiter(
        max_calls_per_second=1,
        max_concurrent=1,
        budget_fraction=0.1,
    )
    assert limiter._max_calls_per_second == 1


def test_budget_fraction_default_is_08():
    """Default budget_fraction leaves headroom (80%)."""
    limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=5)
    assert limiter._max_calls_per_second == 8


async def test_rate_limiter_sdk_cancelled_error_settles_caller_and_keeps_worker_alive():
    """An SDK callback raising CancelledError settles its caller without killing the worker."""
    limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=1)

    async def cancelled_call() -> str:
        raise asyncio.CancelledError("sdk cancelled")

    async def ok_call() -> str:
        return "ok"

    try:
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(limiter.submit(cancelled_call, priority=0), timeout=2)

        result = await asyncio.wait_for(limiter.submit(ok_call, priority=0), timeout=2)
        assert result == "ok"
        assert len(limiter._workers) == 1
        assert not limiter._workers[0].done()
    finally:
        await asyncio.wait_for(limiter.stop(), timeout=2)
        assert limiter._workers == []


async def test_rate_limiter_caller_cancellation_keeps_worker_alive():
    """Cancelling a caller task unwinds that waiter while keeping the worker running."""
    limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=1)
    entered = asyncio.Event()
    release = asyncio.Event()

    async def slow_call() -> str:
        entered.set()
        await release.wait()
        return "slow"

    async def ok_call() -> str:
        return "after-cancel"

    caller = asyncio.create_task(limiter.submit(slow_call, priority=0))
    try:
        await asyncio.wait_for(entered.wait(), timeout=2)
        caller.cancel()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(caller, timeout=2)

        release.set()
        result = await asyncio.wait_for(limiter.submit(ok_call, priority=0), timeout=2)
        assert result == "after-cancel"
    finally:
        release.set()
        await asyncio.gather(caller, return_exceptions=True)
        await asyncio.wait_for(limiter.stop(), timeout=2)
        assert limiter._workers == []


async def test_rate_limiter_worker_cancellation_settles_inflight_and_exits_cleanly():
    """Cancelling a worker during shutdown settles its in-flight future and exits."""
    limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=1)
    entered = asyncio.Event()
    release = asyncio.Event()

    async def blocked_call() -> str:
        entered.set()
        await release.wait()
        return "never"

    submit_task = asyncio.create_task(limiter.submit(blocked_call, priority=0))
    try:
        await asyncio.wait_for(entered.wait(), timeout=2)
        workers = list(limiter._workers)
        assert len(workers) == 1
        workers[0].cancel()

        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(submit_task, timeout=2)

        worker_results = await asyncio.wait_for(
            asyncio.gather(*workers, return_exceptions=True),
            timeout=2,
        )
        assert all(worker.done() for worker in workers)
        assert isinstance(worker_results[0], asyncio.CancelledError)
    finally:
        release.set()
        await asyncio.gather(submit_task, return_exceptions=True)
        await asyncio.wait_for(limiter.stop(), timeout=2)
        assert limiter._workers == []


async def test_rate_limiter_stop_drains_queued_calls_and_allows_restart():
    """Stopping settles queued lower-priority calls and leaves the limiter restartable."""
    limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=1)
    entered = asyncio.Event()
    release = asyncio.Event()

    async def first_call() -> str:
        entered.set()
        await release.wait()
        return "first"

    async def queued_call() -> str:
        return "restarted"

    first_task = asyncio.create_task(limiter.submit(first_call, priority=0))
    second_task: asyncio.Task[str] | None = None
    stop_task: asyncio.Task[None] | None = None
    try:
        await asyncio.wait_for(entered.wait(), timeout=2)
        second_task = asyncio.create_task(limiter.submit(queued_call, priority=20))
        await asyncio.sleep(0)

        stop_task = asyncio.create_task(limiter.stop())
        await asyncio.sleep(0)
        release.set()

        assert await asyncio.wait_for(first_task, timeout=2) == "first"
        await asyncio.wait_for(stop_task, timeout=2)
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(second_task, timeout=2)

        assert (
            await asyncio.wait_for(limiter.submit(queued_call, priority=0), timeout=2)
            == "restarted"
        )
    finally:
        release.set()
        await asyncio.gather(
            *(t for t in (first_task, second_task, stop_task) if t is not None),
            return_exceptions=True,
        )
        await asyncio.wait_for(limiter.stop(), timeout=2)
        assert limiter._workers == []


async def test_rate_limiter_sdk_cancelled_error_through_org_hub(org_hub_factory):
    """Org hub async_api_call propagates SDK CancelledError and continues working."""
    hub = await org_hub_factory()
    hub._rate_limiter = MerakiRateLimiter(max_calls_per_second=10, max_concurrent=1)

    async def cancelled_sdk() -> str:
        raise asyncio.CancelledError("sdk cancelled")

    async def ok_sdk() -> str:
        return "ok"

    try:
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(hub.async_api_call(cancelled_sdk, priority=0), timeout=2)

        assert hub.total_api_calls == 0
        assert hub.failed_api_calls == 0

        result = await asyncio.wait_for(hub.async_api_call(ok_sdk, priority=0), timeout=2)
        assert result == "ok"
        assert hub.total_api_calls == 1
    finally:
        await asyncio.wait_for(hub.async_unload(), timeout=2)
