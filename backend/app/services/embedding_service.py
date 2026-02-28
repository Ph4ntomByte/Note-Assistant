from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List

class EmbeddingService:
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            print("Loading embedding model... (first time only)")
            self._model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Model loaded!")
    
    def encode(self, texts: List[str]) -> np.ndarray:
        return self._model.encode(texts, convert_to_numpy=True)
    
    def encode_single(self, text: str) -> np.ndarray:
        return self._model.encode([text], convert_to_numpy=True)[0]
    
    def get_embedding_dimension(self) -> int:
        return 384
