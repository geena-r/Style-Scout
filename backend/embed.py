import sys
import numpy as np
import pandas as pd
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None
BATCH = 32

df = pd.read_csv("data/tops_with_images.csv")
if LIMIT:
    df = df.head(LIMIT)

device = "mps" if torch.backends.mps.is_available() else "cpu"
print("Using device:", device)

model = CLIPModel.from_pretrained("patrickjohncyh/fashion-clip").to(device).eval()
processor = CLIPProcessor.from_pretrained("patrickjohncyh/fashion-clip")

all_vecs = []
kept_ids = []

for start in range(0, len(df), BATCH):
    chunk = df.iloc[start:start + BATCH]
    images, ids = [], []
    for _, row in chunk.iterrows():
        try:
            images.append(Image.open(row["image_path"]).convert("RGB"))
            ids.append(row["article_id"])
        except Exception as e:
            print("Skipping", row["article_id"], e)
    if not images:
        continue

    inputs = processor(images=images, return_tensors="pt").to(device)
    with torch.no_grad():
        feats = model.get_image_features(**inputs)
    if not torch.is_tensor(feats):
        feats = feats.pooler_output
    feats = torch.nn.functional.normalize(feats, dim=-1)
    all_vecs.append(feats.cpu().numpy())
    kept_ids.extend(ids)

    if (start // BATCH) % 10 == 0:
        print(f"{start + len(chunk)} / {len(df)}")

vecs = np.vstack(all_vecs).astype("float32")
if not all_vecs:
    raise RuntimeError("No images were successfully processed.")

vecs = np.vstack(all_vecs).astype("float32")

suffix = "_full" if LIMIT is None else f"_{LIMIT}"

np.save(f"outputs/embeddings{suffix}.npy", vecs)
np.save(f"outputs/article_ids{suffix}.npy", np.array(kept_ids))

print("Saved embeddings:", vecs.shape)
print("Saved article IDs:", len(kept_ids))
