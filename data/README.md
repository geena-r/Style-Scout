# Data Directory
This folder contains the processed data used by the Style Scout visual search engine. 

## Included in this Repository
- **`final_tops_catalog.csv`**: This is our filtered catalog. It contains only the tops (shirts, blouses, sweaters) from the original 105k H&M dataset. The file includes the `article_id`, product name, image URL, and price, merged together so the backend can easily retrieve item details for the topn5 search results.

## Not Included (Too Large for GitHub)
The following files are generated locally by the indexing scripts in the `backend/` folder and are ignored by Git. They must be present on your local machine to run the app:
- `images/`: The raw image folder downloaded from Kaggle.
- `embeddings.npy`: The FashionCLIP vectors for all tops.
- `tops.index`: The FAISS vector index used for fast similarity search.
