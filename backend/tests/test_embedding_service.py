import pytest
import numpy as np
from unittest.mock import MagicMock, patch


@pytest.fixture
def mock_model():
    model = MagicMock()
    model.encode = MagicMock(side_effect=lambda texts, convert_to_numpy=True: (
        np.random.rand(len(texts), 384).astype(np.float32)
        if isinstance(texts, list)
        else np.random.rand(1, 384).astype(np.float32)
    ))
    return model


@pytest.fixture
def service(mock_model):
    from app.services.embedding_service import EmbeddingService
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    svc = EmbeddingService()
    svc._model = mock_model
    EmbeddingService._ready = True
    return svc


def test_encode_returns_2d_array(service):
    texts = ["hello world", "second sentence", "third one"]
    result = service.encode(texts)
    assert result.ndim == 2


def test_encode_correct_row_count(service):
    texts = ["one", "two", "three", "four"]
    result = service.encode(texts)
    assert result.shape[0] == 4


def test_encode_correct_embedding_dimension(service):
    texts = ["test sentence"]
    result = service.encode(texts)
    assert result.shape[1] == 384


def test_encode_single_returns_1d_array(service):
    service._model.encode = MagicMock(
        return_value=np.random.rand(1, 384).astype(np.float32)
    )
    result = service.encode_single("single sentence")
    assert result.ndim == 1


def test_encode_single_correct_dimension(service):
    service._model.encode = MagicMock(
        return_value=np.random.rand(1, 384).astype(np.float32)
    )
    result = service.encode_single("single sentence")
    assert result.shape[0] == 384


def test_encode_empty_list(service):
    service._model.encode = MagicMock(
        return_value=np.empty((0, 384), dtype=np.float32)
    )
    result = service.encode([])
    assert result.shape == (0, 384)


def test_get_embedding_dimension(service):
    assert service.get_embedding_dimension() == 384


def test_is_ready_true_after_load(service):
    assert service.is_ready() is True


def test_is_ready_false_before_load():
    from app.services.embedding_service import EmbeddingService
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    svc = EmbeddingService()
    assert svc.is_ready() is False
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False


def test_singleton_returns_same_instance(service):
    from app.services.embedding_service import EmbeddingService
    second = EmbeddingService()
    assert service is second