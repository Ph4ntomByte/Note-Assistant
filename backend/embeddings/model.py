import numpy as np

def embed_text(text: str):
    np.random.seed(abs(hash(text)) % (2 ** 32))
    return np.random.rand(768).astype("float32")
