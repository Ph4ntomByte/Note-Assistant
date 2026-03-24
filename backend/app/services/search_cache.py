import os
import logging
from collections import OrderedDict
from typing import List, Dict, Optional, Tuple

logger = logging.getLogger(__name__)

CACHE_SIZE = int(os.getenv("SEARCH_CACHE_SIZE", "100"))


class SearchCache:
    _instance = None
    _cache = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SearchCache, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if self._cache is None:
            self._cache: OrderedDict[str, List[Dict]] = OrderedDict()

    def _make_key(self, query: str, k: int, tags: Optional[List[str]]) -> str:
        tag_part = ",".join(sorted(tags)) if tags else ""
        return f"{query.strip().lower()}|k={k}|tags={tag_part}"

    def get(self, query: str, k: int, tags: Optional[List[str]]) -> Optional[List[Dict]]:
        key = self._make_key(query, k, tags)
        if key in self._cache:
            self._cache.move_to_end(key)
            logger.debug("Cache HIT for query: %s", query)
            return self._cache[key]
        logger.debug("Cache MISS for query: %s", query)
        return None

    def set(self, query: str, k: int, tags: Optional[List[str]], results: List[Dict]) -> None:
        key = self._make_key(query, k, tags)
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = results
        if len(self._cache) > CACHE_SIZE:
            evicted = self._cache.popitem(last=False)
            logger.debug("Cache evicted oldest entry: %s", evicted[0])

    def invalidate(self) -> None:
        count = len(self._cache)
        self._cache.clear()
        logger.debug("Cache invalidated — cleared %d entries", count)

    def size(self) -> int:
        return len(self._cache)