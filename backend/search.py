import faiss
import numpy as np
import pandas as pd


class TopSearchEngine:
    def __init__(self, index_path, catalog_path):
        print("Loading FAISS index and catalog...")
        self.index = faiss.read_index(index_path)
        self.catalog = pd.read_csv(catalog_path)
        print(f"Ready! Loaded {self.index.ntotal} items.")

    def search(self, query_vector, top_k=5):
        # FAISS wants a 2D float32 array with shape (1, dim)
        query = np.asarray(query_vector, dtype="float32").reshape(1, -1)
        distances, indices = self.index.search(query, top_k)

        results = []
        for idx, score in zip(indices[0], distances[0]):
            if idx == -1:  # -1 means no match found
                continue

            row = self.catalog.iloc[idx]
            results.append({
                "article_id": row["article_id"],
                "title": row["prod_name"],
                "price": row["price"],
                "image_url": row["image_url"],
                "similarity_score": float(score),
            })

        return results


if __name__ == "__main__":
    engine = TopSearchEngine(
        index_path="../outputs/tops.index",
        catalog_path="../data/final_tops_catalog.csv",
    )

    # Random 512-d vector just to test the pipeline
    test_vector = np.random.rand(512).astype("float32")
    matches = engine.search(test_vector, top_k=5)

    for m in matches:
        print(f"{m['title']} | ${m['price']} | score: {m['similarity_score']:.4f}")
