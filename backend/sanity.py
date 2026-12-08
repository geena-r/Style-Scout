import numpy as np
import pandas as pd

vecs = np.load("outputs/embeddings_1000.npy")
ids = np.load("outputs/article_ids_1000.npy")
df = pd.read_csv("outputs/tops_with_images.csv").set_index("article_id")

q = 0  # try other numbers
scores = vecs @ vecs[q]
top = np.argsort(-scores)[:6]

for i in top:
    row = df.loc[ids[i]]
    print(round(float(scores[i]), 3), row["prod_name"], "|", row["colour_group_name"])
