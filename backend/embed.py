
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
CATALOG_PATH = DATA / "final_tops_catalog.csv"
MODEL_NAME = "patrickjohncyh/fashion-clip"

BATCH_SIZE = 32
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None

def find_column(df, choices, required=True):
    for name in choices:
        if name in df.columns:
            return name
    if required:
        raise ValueError(
            f"Missing required column. Expected one of {choices}. "
            f"Available columns: {df.columns.tolist()}"
        )
    return None

def resolve_image_path(value):
    raw = str(value).strip().replace("\\", "/")
    if not raw or raw.lower() == "nan":
        return None

    path = Path(raw)
    candidates = [
        path if path.is_absolute() else ROOT / path,
        DATA / "images" / Path(raw).name,
    ]

    # Handle paths that already contain "data/images/"
    marker = "data/images/"
    if marker in raw:
        relative = raw.split(marker, 1)[1]
        candidates.insert(0, DATA / "images" / relative)

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    return None

def main():
    if not CATALOG_PATH.is_file():
        raise FileNotFoundError(f"Catalog not found: {CATALOG_PATH}")

    OUTPUTS.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CATALOG_PATH)
    id_col = find_column(df, ["article_id"])
    image_col = find_column(df, ["image_path", "image_url", "image"])
    df[id_col] = df[id_col].astype(str)

    if LIMIT is not None:
        df = df.head(LIMIT).copy()

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print("Catalog:", CATALOG_PATH)
    print("Rows to process:", len(df))
    print("Device:", device)
    print("Loading FashionCLIP...")

    model = CLIPModel.from_pretrained(MODEL_NAME).to(device).eval()
    processor = CLIPProcessor.from_pretrained(MODEL_NAME)

    all_vectors = []
    kept_ids = []
    skipped = 0

    for start in range(0, len(df), BATCH_SIZE):
        chunk = df.iloc[start:start + BATCH_SIZE]
        images = []
        batch_ids = []

        for _, row in chunk.iterrows():
            article_id = str(row[id_col])
            image_path = resolve_image_path(row[image_col])

            if image_path is None:
                print(f"Missing image for {article_id}: {row[image_col]}")
                skipped += 1
                continue

            try:
                with Image.open(image_path) as source:
                    image = source.convert("RGB")
                    images.append(image.copy())
                batch_ids.append(article_id)
            except Exception as exc:
                print(f"Skipping {article_id}: {exc}")
                skipped += 1

        if not images:
            continue

        inputs = processor(
            images=images,
            return_tensors="pt"
        ).to(device)

        with torch.no_grad():
            features = model.get_image_features(**inputs)

        if not torch.is_tensor(features):
            features = features.pooler_output

        features = torch.nn.functional.normalize(features, dim=-1)
        vectors = features.cpu().numpy().astype("float32")

        all_vectors.append(vectors)
        kept_ids.extend(batch_ids)

        print(f"Processed {min(start + BATCH_SIZE, len(df))} / {len(df)}")

    if not all_vectors:
        raise RuntimeError(
            "No images were processed. Check the catalog image paths "
            "and the data/images folder."
        )

    vectors = np.vstack(all_vectors).astype("float32")
    article_ids = np.asarray(kept_ids, dtype=str)

    if len(vectors) != len(article_ids):
        raise RuntimeError("Embedding and article ID counts do not match.")

    np.save(OUTPUTS / "embeddings_full.npy", vectors)
    np.save(OUTPUTS / "article_ids_full.npy", article_ids)

    print("\nEmbedding complete.")
    print("Saved embeddings:", vectors.shape)
    print("Saved article IDs:", len(article_ids))
    print("Skipped rows:", skipped)
    print("Output folder:", OUTPUTS)

if __name__ == "__main__":
    main()
