import os
import pandas as pd

tops = pd.read_csv("outputs/tops.csv")

def image_path(article_id):
    aid = str(article_id).zfill(10)
    return f"data/images/{aid[:3]}/{aid}.jpg"

tops["image_path"] = tops["article_id"].apply(image_path)
tops["has_image"] = tops["image_path"].apply(os.path.exists)

print("Tops total:", len(tops))
print("Tops with image:", tops["has_image"].sum())

tops = tops[tops["has_image"]].drop(columns="has_image")
tops.to_csv("outputs/tops_with_images.csv", index=False)
print("Saved outputs/tops_with_images.csv")
