import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

from app.modules.orchestration.schemas.policies import RetryPolicy

T = TypeVar("T")


class RetryExecutor:
    async def run(self, operation: Callable[[], Awaitable[T]], policy: RetryPolicy) -> T:
        attempts = 0
        last_error: Exception | None = None
        while attempts <= policy.max_attempts:
            try:
                return await operation()
            except Exception as exc:
                last_error = exc
                attempts += 1
                if attempts > policy.max_attempts or exc.__class__.__name__ not in policy.retryable_errors:
                    break
                await asyncio.sleep(policy.backoff_seconds * attempts)
        if last_error is None:
            raise RuntimeError("Retry operation failed without an exception")
        raise last_error
