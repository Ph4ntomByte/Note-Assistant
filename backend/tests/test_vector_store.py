import pytest
import numpy as np
from app.services.vector_store import VectorStore


@pytest.fixture(autouse=True)
def fresh_store(tmp_data_dir):
    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None
    yield
    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None


def make_vectors(n, dim=384):
    return np.random.rand(n, dim).astype(np.float32)


def test_new_store_is_empty():
    store = VectorStore()
    assert len(store._vectors) == 0
    assert len(store._id_map) == 0


def test_add_vectors_increases_count():
    store = VectorStore()
    vectors = make_vectors(3)
    store.add_vectors(vectors, ["note_a_chunk_0", "note_a_chunk_1", "note_a_chunk_2"])
    assert len(store._vectors) == 3


def test_add_vectors_maps_ids_correctly():
    store = VectorStore()
    vectors = make_vectors(2)
    ids = ["note_a_chunk_0", "note_a_chunk_1"]
    store.add_vectors(vectors, ids)
    assert store._id_map[0] == "note_a_chunk_0"
    assert store._id_map[1] == "note_a_chunk_1"


def test_add_vectors_multiple_notes_appends():
    store = VectorStore()
    store.add_vectors(make_vectors(2), ["note_a_chunk_0", "note_a_chunk_1"])
    store.add_vectors(make_vectors(2), ["note_b_chunk_0", "note_b_chunk_1"])
    assert len(store._vectors) == 4
    assert store._id_map[2] == "note_b_chunk_0"
    assert store._id_map[3] == "note_b_chunk_1"


def test_search_returns_k_results():
    store = VectorStore()
    store.add_vectors(make_vectors(10), [f"note_a_chunk_{i}" for i in range(10)])
    query = make_vectors(1)[0]
    results = store.search(query, k=3)
    assert len(results) == 3


def test_search_returns_tuples_of_id_and_score():
    store = VectorStore()
    store.add_vectors(make_vectors(5), [f"note_a_chunk_{i}" for i in range(5)])
    results = store.search(make_vectors(1)[0], k=2)
    for chunk_id, score in results:
        assert isinstance(chunk_id, str)
        assert isinstance(score, float)


def test_search_scores_between_minus_one_and_one():
    store = VectorStore()
    store.add_vectors(make_vectors(5), [f"note_a_chunk_{i}" for i in range(5)])
    results = store.search(make_vectors(1)[0], k=5)
    for _, score in results:
        assert -1.0 <= score <= 1.0


def test_search_results_ordered_descending():
    store = VectorStore()
    store.add_vectors(make_vectors(5), [f"note_a_chunk_{i}" for i in range(5)])
    results = store.search(make_vectors(1)[0], k=5)
    scores = [score for _, score in results]
    assert scores == sorted(scores, reverse=True)


def test_search_empty_store_returns_empty():
    store = VectorStore()
    result = store.search(make_vectors(1)[0], k=5)
    assert result == []


def test_search_k_larger_than_store_returns_all():
    store = VectorStore()
    store.add_vectors(make_vectors(3), [f"note_a_chunk_{i}" for i in range(3)])
    results = store.search(make_vectors(1)[0], k=10)
    assert len(results) == 3


def test_remove_vectors_by_note_id():
    store = VectorStore()
    store.add_vectors(make_vectors(3), ["note_a_chunk_0", "note_a_chunk_1", "note_a_chunk_2"])
    store.add_vectors(make_vectors(2), ["note_b_chunk_0", "note_b_chunk_1"])
    store.remove_vectors_by_note_id("note_a")
    assert len(store._vectors) == 2
    assert all("note_b" in v for v in store._id_map.values())


def test_remove_nonexistent_note_does_nothing():
    store = VectorStore()
    store.add_vectors(make_vectors(2), ["note_a_chunk_0", "note_a_chunk_1"])
    store.remove_vectors_by_note_id("note_xyz")
    assert len(store._vectors) == 2


def test_remove_reindexes_correctly():
    store = VectorStore()
    store.add_vectors(make_vectors(3), ["note_a_chunk_0", "note_b_chunk_0", "note_c_chunk_0"])
    store.remove_vectors_by_note_id("note_b")
    assert store._id_map[0] == "note_a_chunk_0"
    assert store._id_map[1] == "note_c_chunk_0"


def test_persist_and_reload(tmp_data_dir):
    store = VectorStore()
    vectors = make_vectors(3)
    ids = ["note_a_chunk_0", "note_a_chunk_1", "note_a_chunk_2"]
    store.add_vectors(vectors, ids)

    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None

    reloaded = VectorStore()
    assert len(reloaded._vectors) == 3
    assert reloaded._id_map[0] == "note_a_chunk_0"
    assert reloaded._id_map[2] == "note_a_chunk_2"


def test_persist_after_delete(tmp_data_dir):
    store = VectorStore()
    store.add_vectors(make_vectors(3), ["note_a_chunk_0", "note_b_chunk_0", "note_c_chunk_0"])
    store.remove_vectors_by_note_id("note_b")

    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None

    reloaded = VectorStore()
    assert len(reloaded._vectors) == 2
    assert all("note_b" not in v for v in reloaded._id_map.values())