import io
import hashlib
from pathlib import Path
from collections import OrderedDict

import faiss
import numpy as np
import pandas as pd
import torch

from PIL import Image
from flask import Flask, request, jsonify, send_from_directory
from transformers import CLIPModel, CLIPProcessor


ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"
DATA = ROOT / "data"
print(f"DEBUG: Looking for files in {OUTPUTS} and {DATA}")

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


embedding_cache = OrderedDict()
CACHE_LIMIT = 100

device = "mps" if torch.backends.mps.is_available() else "cpu"

print("Loading FashionCLIP on", device)

model_name = "patrickjohncyh/fashion-clip"

model = CLIPModel.from_pretrained(model_name).to(device).eval()
processor = CLIPProcessor.from_pretrained(model_name)


index = faiss.read_index(str(OUTPUTS / "tops_full.index"))

article_ids = np.load(
    OUTPUTS / "article_ids_full.npy"
).astype(str)

catalog = pd.read_csv(DATA / "final_tops_catalog.csv")

catalog["article_id"] = catalog["article_id"].astype(str)

products = catalog.set_index("article_id")

if len(article_ids) != index.ntotal:
    raise ValueError("FAISS index and article ID counts do not match")

print("API ready! Indexed products:", index.ntotal)

@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": "Image is too large. Maximum size is 10 MB."
    }), 413

@app.route("/images/<path:filename>")
def serve_image(filename):
    return send_from_directory(DATA / "images", filename)

def get_image_embedding(image_bytes):

    image_hash = hashlib.sha256(image_bytes).hexdigest()

    if image_hash in embedding_cache:
        embedding_cache.move_to_end(image_hash)

        print("Embedding cache hit")

        return embedding_cache[image_hash]

    image = Image.open(
        io.BytesIO(image_bytes)
    ).convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="pt"
    ).to(device)

    with torch.no_grad():
        features = model.get_image_features(**inputs)

    vector = torch.nn.functional.normalize(
        features,
        dim=-1
    )

    query_vector = vector.cpu().numpy().astype("float32")

    embedding_cache[image_hash] = query_vector

    if len(embedding_cache) > CACHE_LIMIT:
        embedding_cache.popitem(last=False)

    print("Embedding cache miss")

    return query_vector


@app.route("/search", methods=["POST"])
def search():

    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "No image uploaded. Please select an image."
        }), 400

    image_file = request.files["image"]

    if image_file.filename == "":
        return jsonify({
            "success": False,
            "error": "No file selected."
        }), 400

    try:

        image_bytes = image_file.read()

        if not image_bytes:
            return jsonify({
                "success": False,
                "error": "The uploaded file is empty."
            }), 400

        # Validate image
        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.verify()

        except Exception:
            return jsonify({
                "success": False,
                "error": "Invalid or corrupted image file."
            }), 400

        query_vector = get_image_embedding(image_bytes)

        distances, indices = index.search(query_vector, 5)

        results = []

        for idx, score in zip(indices[0], distances[0]):

            if idx == -1:
                continue

            article_id = str(article_ids[idx])

            if article_id not in products.index:
                continue

            row = products.loc[article_id]

            image_path = str(row["image_path"]).replace("\\", "/")

            filename = image_path.split("data/images/")[-1]

            results.append({
                "article_id": article_id,
                "title": row["prod_name"],
                "image_url": f"/images/{filename}",
                "similarity_score": float(score)
            })

        return jsonify({
            "success": True,
            "results": results
        })

    except Exception as e:

        print("Search error:", e)

        return jsonify({
            "success": False,
            "error": "An unexpected error occurred during image search."
        }), 500


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Style Scout API is running!",
        "indexed_products": index.ntotal,
        "cached_embeddings": len(embedding_cache)
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
