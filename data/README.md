# Style Scout: (Nyshea)

- outputs/tops.index: FAISS IndexFlatIP with 35,586 tops
- outputs/embeddings.npy: (35586, 512), normalized
- outputs/article_ids.npy: row i here = row i in the index
- outputs/tops_with_images.csv: item details and image paths
- outputs/prices.csv: estimated prices (318 tops have none)

Model: patrickjohncyh/fashion-clip, loaded with transformers.
Normalize query vectors before searching.
Put the Kaggle images folder at data/images/.
