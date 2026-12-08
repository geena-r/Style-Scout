import pandas as pd

df = pd.read_csv("data/articles.csv")

TOP_TYPES = [
    "Sweater", "T-shirt", "Top", "Blouse",
    "Shirt", "Vest top", "Hoodie", "Cardigan",
]

tops = df[
    (df["product_group_name"] == "Garment Upper body")
    & (df["product_type_name"].isin(TOP_TYPES))
]

print("Tops found:", len(tops))
print(tops["product_type_name"].value_counts())

tops.to_csv("outputs/tops.csv", index=False)
print("Saved outputs/tops.csv")
