import faiss
import numpy as np
import pandas as pd


class TopSearchEngine:
    def __init__(self, index_path, catalog_path, article_ids_path):
        self.index = faiss.read_index(index_path)
        self.catalog = pd.read_csv(catalog_path)
        self.article_ids = np.load(article_ids_path).astype(str)

        self.catalog["article_id"] = (
            self.catalog["article_id"].astype(str)
        )

        self.products = self.catalog.set_index("article_id")

        if len(self.article_ids) != self.index.ntotal:
            raise ValueError("Index and article ID counts do not match")

        print(f"Loaded {self.index.ntotal} products")


    def search(self, query_vector, top_k=5):
        query = np.asarray(
            query_vector, dtype="float32"
        ).reshape(1, -1)

        distances, indices = self.index.search(query, top_k)

        results = []

        for idx, score in zip(indices[0], distances[0]):
            if idx == -1:
                continue

            article_id = self.article_ids[idx]

            if article_id not in self.products.index:
                continue

            row = self.products.loc[article_id]

            results.append({
                "article_id": article_id,
                "title": row["prod_name"],
                "image_url": row["image_path"],
                "similarity_score": float(score)
            })

        return results


if __name__ == "__main__":
    engine = TopSearchEngine(
        "outputs/tops_100.index",
        "data/tops_with_images.csv",
        "outputs/article_ids_100.npy"
    )

    test_vector = np.load("outputs/embeddings_100.npy")[0]

    matches = engine.search(test_vector, top_k=5)

    for item in matches:
        print(item["title"], item["similarity_score"])
