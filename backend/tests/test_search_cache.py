import pytest
from app.services.search_cache import SearchCache


@pytest.fixture(autouse=True)
def reset_cache():
    # Reset by clearing cache contents rather than destroying the singleton
    sc = SearchCache()
    sc._cache.clear()
    yield
    sc._cache.clear()


@pytest.fixture
def cache():
    return SearchCache()


def test_new_cache_is_empty(cache):
    assert cache.size() == 0


def test_get_miss_returns_none(cache):
    assert cache.get("query", 5, None) is None


def test_set_and_get(cache):
    results = [{"note_id": "n1", "title": "T"}]
    cache.set("ml", 5, None, results)
    assert cache.get("ml", 5, None) == results


def test_get_hit_moves_to_end(cache):
    cache.set("a", 5, None, [{"id": "1"}])
    cache.set("b", 5, None, [{"id": "2"}])
    cache.get("a", 5, None)
    keys = list(cache._cache.keys())
    assert keys[-1].startswith("a")


def test_size_increments(cache):
    cache.set("q1", 5, None, [])
    cache.set("q2", 5, None, [])
    assert cache.size() == 2


def test_invalidate_clears_cache(cache):
    cache.set("q1", 5, None, [])
    cache.set("q2", 5, None, [])
    cache.invalidate()
    assert cache.size() == 0


def test_invalidated_cache_misses(cache):
    cache.set("ml", 5, None, [{"id": "1"}])
    cache.invalidate()
    assert cache.get("ml", 5, None) is None


def test_cache_key_includes_tags(cache):
    results = [{"note_id": "n1"}]
    cache.set("ml", 5, ["lecture"], results)
    assert cache.get("ml", 5, ["lecture"]) == results
    assert cache.get("ml", 5, None) is None
    assert cache.get("ml", 5, ["other"]) is None


def test_cache_key_tags_order_independent(cache):
    results = [{"note_id": "n1"}]
    cache.set("ml", 5, ["b", "a"], results)
    assert cache.get("ml", 5, ["a", "b"]) == results


def test_cache_key_includes_k(cache):
    cache.set("ml", 5, None, [{"id": "a"}])
    cache.set("ml", 10, None, [{"id": "b"}])
    assert cache.get("ml", 5, None) != cache.get("ml", 10, None)


def test_cache_key_lowercases_query(cache):
    cache.set("ML", 5, None, [{"id": "a"}])
    assert cache.get("ml", 5, None) == [{"id": "a"}]


def test_update_existing_key_moves_to_end(cache):
    cache.set("q", 5, None, [{"id": "old"}])
    cache.set("q", 5, None, [{"id": "new"}])
    assert cache.get("q", 5, None) == [{"id": "new"}]
    assert cache.size() == 1


def test_eviction_when_over_capacity(cache):
    # Fill past default capacity by setting many unique keys
    for i in range(105):
        cache.set(f"query_{i}", 5, None, [{"id": str(i)}])
    # Cache should be at most CACHE_SIZE (100)
    assert cache.size() <= 100
    # Earliest entries should be evicted
    assert cache.get("query_0", 5, None) is None


def test_singleton_same_instance():
    c1 = SearchCache()
    c2 = SearchCache()
    assert c1 is c2