import pytest
import tempfile
import os

@pytest.fixture
def tmp_data_dir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    return tmp_path