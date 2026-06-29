"""
SharedMemory - Thread-safe shared memory store for workflow context.
Persisted to JSON for durability across restarts.
"""
import json
import os
import asyncio
from datetime import datetime


class SharedMemory:
    """Thread-safe shared memory store for workflow context."""

    def __init__(self, workflow_id: str, storage_dir: str = "data/workflows"):
        self.workflow_id = workflow_id
        self.storage_path = os.path.join(storage_dir, f"{workflow_id}.json")
        self._store = {}
        self._lock = asyncio.Lock()
        os.makedirs(storage_dir, exist_ok=True)
        self._load()

    def _load(self):
        """Load persisted state from disk if it exists."""
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r') as f:
                self._store = json.load(f)

    async def set(self, key: str, value):
        """Set a value in the store."""
        async with self._lock:
            self._store[key] = value
            self._persist()

    async def get(self, key: str, default=None):
        """Get a value from the store."""
        async with self._lock:
            return self._store.get(key, default)

    async def append(self, key: str, value):
        """Append a value to a list in the store."""
        async with self._lock:
            if key not in self._store:
                self._store[key] = []
            self._store[key].append(value)
            self._persist()

    async def get_all(self) -> dict:
        """Get the entire store as a dict."""
        async with self._lock:
            return dict(self._store)

    def _persist(self):
        """Persist the store to disk as JSON."""
        with open(self.storage_path, 'w') as f:
            json.dump(self._store, f, indent=2, default=str)
