from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn

DATA = Path(__file__).parent
df = pd.read_csv(DATA / "data/apartments.csv")

print(sklearn.__version__)
print(pd.__version__)

print(df.head())
print(df.shape)

print(df.describe())
df.info()

print(df.groupby("district")["price_kr"].mean().round().sort_values(ascending=False))

# Exercise 5
# Label (y): price_kr
# Features (X): area_m2, distance_center_km, rooms
# Regression because data is numbers

