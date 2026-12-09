import numpy as np
import faiss
from config import EMBEDDING_MODEL, EMBEDDING_DIMENSION

def embed_texts(client, texts, task_type):
    vectors = []
    batch_size = 50
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config={
                "task_type": task_type,
                "output_dimensionality": EMBEDDING_DIMENSION
            }
        )
        vectors.extend([item.values for item in result.embeddings])
    matrix = np.asarray(vectors, dtype="float32")
    if matrix.size == 0:
        raise ValueError("No embeddings were returned.")
    faiss.normalize_L2(matrix)
    return matrix
