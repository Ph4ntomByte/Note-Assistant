import os


class ConfigService:
    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if self._config is None:
            self._config = {
                "chunk_size": int(os.getenv("CHUNK_SIZE", "500")),
                "overlap": int(os.getenv("CHUNK_OVERLAP", "50")),
            }

    def get(self) -> dict:
        return dict(self._config)

    def update(self, chunk_size: int, overlap: int) -> dict:
        if chunk_size < 100 or chunk_size > 2000:
            raise ValueError("chunk_size must be between 100 and 2000")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be between 0 and chunk_size")
        self._config["chunk_size"] = chunk_size
        self._config["overlap"] = overlap
        return dict(self._config)