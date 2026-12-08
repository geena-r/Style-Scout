import pandas as pd

PATH = "/Users/nyshea/Desktop/h-and-m-personalized-fashion-recommendations/transactions_train.csv"

tops = pd.read_csv("outputs/tops_with_images.csv")
wanted = set(tops["article_id"])

parts = []
for chunk in pd.read_csv(PATH, usecols=["article_id", "price"], chunksize=1_000_000):
    parts.append(chunk[chunk["article_id"].isin(wanted)])
    print("read", len(parts), "chunks")

sales = pd.concat(parts)
prices = sales.groupby("article_id")["price"].median().reset_index()
prices = prices.rename(columns={"price": "price_normalized"})

# Unofficial scale factor, for display only
prices["price_approx_usd"] = (prices["price_normalized"] * 590).round(2)

prices.to_csv("outputs/prices.csv", index=False)
print("Priced", len(prices), "of", len(wanted), "tops")
print(prices["price_approx_usd"].describe())
