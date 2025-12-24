import faiss
import numpy as np
from embeddings.model import embed_text

class SemanticIndex:
    def __init__(self):
        self.texts = []
        self.ids = []
        self.dim = 768
        self.index = faiss.IndexFlatL2(self.dim)

    def add_text(self, text: str, id: str):
        vec = embed_text(text)
        self.index.add(np.array([vec], dtype=np.float32))
        self.texts.append(text)
        self.ids.append(id)

    def search(self, query: str, k: int = 5):
        vec = embed_text(query)
        D, I = self.index.search(np.array([vec], dtype=np.float32), k)
        results = []
        for idx in I[0]:
            if idx < len(self.texts):
                results.append({"id": self.ids[idx], "text": self.texts[idx]})
        return results
    