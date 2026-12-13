import faiss
import numpy as np

vecs = np.load("outputs/embeddings_full.npy")

index = faiss.IndexFlatIP(vecs.shape[1])
index.add(vecs)

faiss.write_index(index, "outputs/tops_full.index")

print("Indexed products:", index.ntotal)
print("Vector dimensions:", vecs.shape[1])
