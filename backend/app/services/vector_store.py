import numpy as np
from typing import List, Tuple
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity

class VectorStore:
    def __init__(self, session_id: str = "default"):
        self.session_id = session_id
        self._vectors: List = []
        self._id_map: dict = {}
        self.data_path = f"data/vector_store_{session_id}.pkl"
        os.makedirs("data", exist_ok=True)
        self.load_index()

    def add_vectors(self, vectors: np.ndarray, chunk_ids: List[str]):
        start_idx = len(self._vectors)
        for i, vector in enumerate(vectors):
            self._vectors.append(vector)
            self._id_map[start_idx + i] = chunk_ids[i]
        self.save_index()

    def search(self, query_vector: np.ndarray, k: int = 5) -> List[Tuple[str, float]]:
        if len(self._vectors) == 0:
            return []

        vectors_array = np.array(self._vectors)
        query_vector = query_vector.reshape(1, -1)
        similarities = cosine_similarity(query_vector, vectors_array)[0]
        top_k_indices = np.argsort(similarities)[-k:][::-1]

        results = []
        for idx in top_k_indices:
            if idx in self._id_map:
                results.append((self._id_map[idx], float(similarities[idx])))
        return results

    def save_index(self):
        with open(self.data_path, 'wb') as f:
            pickle.dump({'vectors': self._vectors, 'id_map': self._id_map}, f)

    def load_index(self):
        if os.path.exists(self.data_path):
            with open(self.data_path, 'rb') as f:
                data = pickle.load(f)
                self._vectors = data.get('vectors', [])
                self._id_map = data.get('id_map', {})

    def remove_vectors_by_note_id(self, note_id: str):
        indices_to_remove = {idx for idx, cid in self._id_map.items() if cid.startswith(note_id)}
        new_vectors = []
        new_id_map = {}
        for idx, vector in enumerate(self._vectors):
            if idx not in indices_to_remove:
                new_idx = len(new_vectors)
                new_vectors.append(vector)
                new_id_map[new_idx] = self._id_map[idx]
        self._vectors = new_vectors
        self._id_map = new_id_map
        self.save_index()