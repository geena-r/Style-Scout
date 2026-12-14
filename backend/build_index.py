
from pathlib import Path

import faiss
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"

def main():
    embeddings_path = OUTPUTS / "embeddings_full.npy"
    ids_path = OUTPUTS / "article_ids_full.npy"
    index_path = OUTPUTS / "tops_full.index"

    if not embeddings_path.is_file():
        raise FileNotFoundError(f"Missing embeddings: {embeddings_path}")

    if not ids_path.is_file():
        raise FileNotFoundError(f"Missing article IDs: {ids_path}")

    vectors = np.load(embeddings_path).astype("float32")
    article_ids = np.load(ids_path).astype(str)

    if vectors.ndim != 2:
        raise ValueError(f"Expected 2D embeddings, got shape {vectors.shape}")

    if len(vectors) != len(article_ids):
        raise ValueError(
            f"Count mismatch: {len(vectors)} vectors, "
            f"{len(article_ids)} article IDs"
        )

    if len(vectors) == 0:
        raise ValueError("No embeddings found.")

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    if index.ntotal != len(article_ids):
        raise RuntimeError("FAISS index and article ID counts do not match.")

    faiss.write_index(index, str(index_path))

    print("FAISS index built successfully.")
    print("Indexed products:", index.ntotal)
    print("Embedding dimensions:", vectors.shape[1])
    print("Saved index:", index_path)

if __name__ == "__main__":
    main()
