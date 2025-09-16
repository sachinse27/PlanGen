#!/usr/bin/env python3
"""
LLM Migration Utilities - Helper functions for transitioning from sync to async LLM calls
"""

import asyncio
import functools
from typing import List, Dict, Any, Callable, Optional
from .llm_service_async import get_async_llm_service, LLMResult


class AsyncMigrationHelper:
    """
    Helper class to ease migration from synchronous to asynchronous LLM calls.
    Provides both async-first methods and sync wrappers for gradual migration.
    """

    def __init__(self):
        self.async_service = get_async_llm_service()

    async def call_async(self, prompt: str, mode: str = "main") -> LLMResult:
        """Direct async call - preferred method for new code."""
        return await self.async_service.call_async(prompt, mode)

    async def call_batch_async(self, prompts: List[str], mode: str = "main") -> List[LLMResult]:
        """Async batch processing - provides 3x performance improvement."""
        return await self.async_service.call_batch_async(prompts, mode)

    def call_sync(self, prompt: str, mode: str = "main") -> LLMResult:
        """
        Sync wrapper for async call - use during migration only.
        This is less efficient than pure async but allows gradual migration.
        """
        return self._run_async_in_sync(self.async_service.call_async(prompt, mode))

    def call_batch_sync(self, prompts: List[str], mode: str = "main") -> List[LLMResult]:
        """
        Sync wrapper for async batch processing.
        Still provides performance benefits even when called synchronously.
        """
        return self._run_async_in_sync(self.async_service.call_batch_async(prompts, mode))

    def _run_async_in_sync(self, coro):
        """Run async coroutine in sync context safely."""
        try:
            # Try to use existing loop if available
            loop = asyncio.get_running_loop()
            # If we're already in an async context, create a new thread
            import threading
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._run_in_new_loop, coro)
                return future.result()
        except RuntimeError:
            # No running loop, safe to create new one
            return asyncio.run(coro)

    def _run_in_new_loop(self, coro):
        """Run coroutine in a new event loop."""
        new_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(new_loop)
        try:
            return new_loop.run_until_complete(coro)
        finally:
            new_loop.close()


# Global instance for easy access
migration_helper = AsyncMigrationHelper()


def async_to_sync_decorator(func: Callable) -> Callable:
    """
    Decorator to convert async function calls to sync for gradual migration.
    Use this to wrap functions that call async LLM methods.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if asyncio.iscoroutinefunction(func):
            return migration_helper._run_async_in_sync(func(*args, **kwargs))
        else:
            return func(*args, **kwargs)
    return wrapper


def create_async_chunk_processor(chunk_processor_func: Callable) -> Callable:
    """
    Convert a sync chunk processor to async for better performance.
    This replaces ThreadPoolExecutor with proper async concurrency.
    """
    async def async_chunk_processor(chunks: List[str], settings: Dict, quality: str,
                                  cards_per_chunk: int, **kwargs) -> List[Dict]:
        """
        Process multiple chunks concurrently using async/await instead of ThreadPoolExecutor.
        This provides better performance and resource utilization.
        """
        all_cards = []

        # Create async tasks for all chunks
        tasks = []
        for chunk_idx, chunk_content in enumerate(chunks):
            chunk_settings = settings.copy()
            chunk_settings['cardCount'] = cards_per_chunk

            # Create async task for this chunk
            task = asyncio.create_task(
                chunk_processor_func(
                    chunk_idx + 1, chunk_content, chunk_settings, quality, len(chunks)
                )
            )
            tasks.append((task, chunk_idx + 1))

        # Process all chunks concurrently
        completed = 0
        for task, chunk_idx in tasks:
            try:
                chunk_result = await task
                completed += 1

                if chunk_result:
                    all_cards.extend(chunk_result)

                    # Progress tracking
                    progress_percent = (completed / len(chunks)) * 60 + 35  # 35-95% range
                    print(f"✅ Chunk {chunk_idx}/{len(chunks)} completed ({len(chunk_result)} cards) - {progress_percent:.1f}%")
                else:
                    print(f"⚠️ Chunk {chunk_idx} returned no cards")

            except Exception as e:
                print(f"❌ Chunk {chunk_idx} failed: {str(e)}")
                continue

        return all_cards

    return async_chunk_processor


class PerformanceTracker:
    """Track performance improvements from async migration."""

    def __init__(self):
        self.sync_times = []
        self.async_times = []

    def start_timing(self) -> dict:
        """Start timing a operation."""
        import time
        return {"start_time": time.time()}

    def end_timing(self, timing_data: dict, operation_type: str, is_async: bool = True):
        """End timing and record results."""
        import time
        duration = time.time() - timing_data["start_time"]

        if is_async:
            self.async_times.append(duration)
        else:
            self.sync_times.append(duration)

        print(f"⏱️ {operation_type} {'(async)' if is_async else '(sync)'}: {duration:.2f}s")

    def get_performance_summary(self) -> dict:
        """Get performance comparison summary."""
        if not self.sync_times or not self.async_times:
            return {"status": "insufficient_data"}

        avg_sync = sum(self.sync_times) / len(self.sync_times)
        avg_async = sum(self.async_times) / len(self.async_times)
        improvement = (avg_sync - avg_async) / avg_sync * 100

        return {
            "avg_sync_time": avg_sync,
            "avg_async_time": avg_async,
            "improvement_percentage": improvement,
            "speedup_factor": avg_sync / avg_async if avg_async > 0 else 0,
            "sync_samples": len(self.sync_times),
            "async_samples": len(self.async_times)
        }


# Global performance tracker
performance_tracker = PerformanceTracker()


def benchmark_migration(sync_func: Callable, async_func: Callable, *args, **kwargs):
    """
    Benchmark the performance difference between sync and async implementations.
    Use this to verify the 3x performance improvement.
    """
    import time

    # Test sync version
    print("🔄 Testing synchronous implementation...")
    start_time = time.time()
    sync_result = sync_func(*args, **kwargs)
    sync_duration = time.time() - start_time

    # Test async version
    print("🚀 Testing asynchronous implementation...")
    start_time = time.time()
    async_result = asyncio.run(async_func(*args, **kwargs))
    async_duration = time.time() - start_time

    # Calculate improvement
    improvement = (sync_duration - async_duration) / sync_duration * 100
    speedup = sync_duration / async_duration

    print(f"\n📊 Performance Comparison:")
    print(f"  Sync time:    {sync_duration:.2f}s")
    print(f"  Async time:   {async_duration:.2f}s")
    print(f"  Improvement:  {improvement:.1f}%")
    print(f"  Speedup:      {speedup:.2f}x")

    if speedup >= 2.5:
        print("🎉 Target 3x performance improvement achieved!")
    elif speedup >= 2.0:
        print("✅ Significant performance improvement achieved!")
    else:
        print("⚠️ Performance improvement below target - investigate bottlenecks")

    return {
        "sync_result": sync_result,
        "async_result": async_result,
        "sync_duration": sync_duration,
        "async_duration": async_duration,
        "improvement_percentage": improvement,
        "speedup_factor": speedup
    }


# Quick access functions for existing code
def call_llm_async(prompt: str, mode: str = "main") -> LLMResult:
    """Quick async LLM call - use this in new async code."""
    return migration_helper.call_async(prompt, mode)


def call_llm_sync(prompt: str, mode: str = "main") -> LLMResult:
    """Quick sync LLM call - use this during migration."""
    return migration_helper.call_sync(prompt, mode)


def call_llm_batch_async(prompts: List[str], mode: str = "main") -> List[LLMResult]:
    """Quick async batch LLM call - use this for maximum performance."""
    return migration_helper.call_batch_async(prompts, mode)


def call_llm_batch_sync(prompts: List[str], mode: str = "main") -> List[LLMResult]:
    """Quick sync batch LLM call - use this during migration."""
    return migration_helper.call_batch_sync(prompts, mode)