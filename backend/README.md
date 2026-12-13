# Backend
This folder contains the Python Flask API and the AI/Vector search logic.
- **app.py**: The main Flask server. Handles API endpoints, loads the AI models (FashionCLIP, FAISS), and processes search requests.
- **build_index.py / embed.py / filter_tops.py**: Scripts used to process the raw Kaggle dataset and build the FAISS index.
- **search.py / sanity.py**: Modules for testing the vector search logic locally.
