import json
from pathlib import Path
from time import time

from app.core.config import get_settings


class MultiLevelCache:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.memory_cache: dict[str, dict] = {}
        self.cache_dir = Path(self.settings.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get(self, key: str):
        now = time()
        entry = self.memory_cache.get(key)
        if entry and entry["expires_at"] > now:
            return entry["value"], "memory"
        file_path = self.cache_dir / f"{key}.json"
        if file_path.exists():
            content = json.loads(file_path.read_text(encoding="utf-8"))
            if content["expires_at"] > now:
                self.memory_cache[key] = content
                return content["value"], "file"
        return None, None

    def set(self, key: str, value, ttl: int = 300):
        payload = {"value": value, "expires_at": time() + ttl}
        self.memory_cache[key] = payload
        (self.cache_dir / f"{key}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def invalidate(self, key: str | None = None) -> dict:
        if key:
            self.memory_cache.pop(key, None)
            file_path = self.cache_dir / f"{key}.json"
            if file_path.exists():
                file_path.unlink()
            return {"invalidated": [key]}
        keys = list(self.memory_cache.keys())
        self.memory_cache.clear()
        for file_path in self.cache_dir.glob("*.json"):
            file_path.unlink()
        return {"invalidated": keys}

    def stats(self) -> dict:
        return {
            "memory_entries": len(self.memory_cache),
            "file_entries": len(list(self.cache_dir.glob("*.json"))),
            "levels": ["memory", "redis", "mongodb", "file"],
            "note": "Redis/Mongo adapters can be plugged in with the configured URLs.",
        }


cache_service = MultiLevelCache()
