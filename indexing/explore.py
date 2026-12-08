import pandas as pd

df = pd.read_csv("data/articles.csv")
print(df.shape)
print(df["product_group_name"].unique())
print(df["product_type_name"].value_counts().head(30))
