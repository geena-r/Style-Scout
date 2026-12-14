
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
from flask_cors import CORS
from transformers import CLIPModel, CLIPProcessor

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
IMAGE_ROOT = DATA / "images"
CATALOG_PATH = DATA / "final_tops_catalog.csv"
MODEL_NAME = "patrickjohncyh/fashion-clip"

app = Flask(__name__)
CORS(app)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

CACHE_LIMIT = 100
embedding_cache = OrderedDict()

def find_column(df, choices, required=True):
    for name in choices:
        if name in df.columns:
            return name
    if required:
        raise ValueError(
            f"Missing catalog column. Expected one of {choices}. "
            f"Available columns: {df.columns.tolist()}"
        )
    return None

def image_relative_path(value):
    raw = str(value).strip().replace("\\", "/")
    marker = "data/images/"

    if marker in raw:
        return raw.split(marker, 1)[1]

    if raw.startswith("images/"):
        return raw[len("images/"):]

    return Path(raw).name

def numeric_price(value):
    if value is None or pd.isna(value):
        return None
    try:
        cleaned = str(value).replace("$", "").replace(",", "").strip()
        return float(cleaned)
    except (TypeError, ValueError):
        return None

if not CATALOG_PATH.is_file():
    raise FileNotFoundError(f"Catalog not found: {CATALOG_PATH}")

index_path = OUTPUTS / "tops_full.index"
ids_path = OUTPUTS / "article_ids_full.npy"

if not index_path.is_file() or not ids_path.is_file():
    raise FileNotFoundError(
        "FAISS files are missing. Run backend/embed.py and "
        "backend/build_index.py first."
    )

print("Loading catalog...")
catalog = pd.read_csv(CATALOG_PATH)

ID_COL = find_column(catalog, ["article_id"])
NAME_COL = find_column(
    catalog, ["prod_name", "product_name", "title", "name"],
    required=False
)
IMAGE_COL = find_column(
    catalog, ["image_path", "image_url", "image"]
)
PRICE_COL = find_column(
    catalog, ["price", "price_approx_usd", "price_usd"],
    required=False
)

catalog[ID_COL] = catalog[ID_COL].astype(str)
products = catalog.drop_duplicates(ID_COL).set_index(ID_COL)

print("Loading FAISS index...")
index = faiss.read_index(str(index_path))
article_ids = np.load(ids_path).astype(str)

if index.ntotal != len(article_ids):
    raise ValueError(
        f"FAISS index contains {index.ntotal} vectors but "
        f"{len(article_ids)} article IDs were loaded."
    )

missing_ids = sum(article_id not in products.index for article_id in article_ids)
if missing_ids:
    raise ValueError(
        f"{missing_ids} indexed article IDs are missing from the catalog. "
        "Rebuild embeddings and index from the same catalog."
    )

device = "mps" if torch.backends.mps.is_available() else "cpu"
print("Loading FashionCLIP on", device)

model = CLIPModel.from_pretrained(MODEL_NAME).to(device).eval()
processor = CLIPProcessor.from_pretrained(MODEL_NAME)

print("API ready. Indexed products:", index.ntotal)

def get_image_embedding(image_bytes):
    image_hash = hashlib.sha256(image_bytes).hexdigest()

    if image_hash in embedding_cache:
        embedding_cache.move_to_end(image_hash)
        print("Embedding cache hit")
        return embedding_cache[image_hash]

    with Image.open(io.BytesIO(image_bytes)) as source:
        image = source.convert("RGB")

    inputs = processor(images=image, return_tensors="pt").to(device)

    with torch.no_grad():
        features = model.get_image_features(**inputs)

    if not torch.is_tensor(features):
        features = features.pooler_output

    features = torch.nn.functional.normalize(features, dim=-1)
    vector = features.cpu().numpy().astype("float32")

    embedding_cache[image_hash] = vector
    if len(embedding_cache) > CACHE_LIMIT:
        embedding_cache.popitem(last=False)

    print("Embedding cache miss")
    return vector

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "error": "Image is too large. Maximum size is 10 MB."
    }), 413

@app.route("/", methods=["GET"])
def home():
    return send_from_directory(ROOT / "frontend", "index.html")

@app.route("/<path:filename>", methods=["GET"])
def serve_frontend(filename):
    return send_from_directory(ROOT / "frontend", filename)

@app.route("/images/<path:filename>", methods=["GET"])
def serve_image(filename):
    return send_from_directory(IMAGE_ROOT, filename)

@app.route("/search", methods=["POST", "OPTIONS"])
def search():
    if request.method == "OPTIONS":
        return ("", 204)

    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "No image uploaded. Please select an image."
        }), 400

    image_file = request.files["image"]

    if not image_file.filename:
        return jsonify({
            "success": False,
            "error": "No file selected."
        }), 400

    image_bytes = image_file.read()

    if not image_bytes:
        return jsonify({
            "success": False,
            "error": "The uploaded image is empty."
        }), 400

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            image.verify()
    except Exception:
        return jsonify({
            "success": False,
            "error": "Invalid or corrupted image file."
        }), 400

    try:
        query_vector = get_image_embedding(image_bytes)
        distances, indices = index.search(query_vector, min(20, index.ntotal))

        results = []

        for idx, score in zip(indices[0], distances[0]):
            if idx < 0:
                continue

            article_id = str(article_ids[idx])
            row = products.loc[article_id]

            if isinstance(row, pd.DataFrame):
                row = row.iloc[0]

            image_path = image_relative_path(row[IMAGE_COL])
            title = (
                str(row[NAME_COL])
                if NAME_COL and pd.notna(row[NAME_COL])
                else f"Product {article_id}"
            )

            price = (
                numeric_price(row[PRICE_COL])
                if PRICE_COL else None
            )

            results.append({
                "article_id": article_id,
                "title": title,
                "price": price,
                "image_url": f"/images/{image_path}",
                "similarity_score": float(score)
            })

            if len(results) == 5:
                break

        return jsonify({
            "success": True,
            "results": results
        })

    except Exception as exc:
        app.logger.exception("Search failed")
        return jsonify({
            "success": False,
            "error": "An unexpected error occurred during image search."
        }), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
