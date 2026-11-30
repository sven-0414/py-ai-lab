from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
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

# Exercise 6
# For each case, say if it's supervised or unsupervised, and if supervised, regression or
# classification.
# a) Supervised, regression
# b) Supervised, classification
# c) Unsupervised, clustering
# d) Supervised, regression
# e) Supervised, classification
# f) Unsupervised, anomaly detection

# Exercise 7
sns.scatterplot(data=df, x="area_m2", y="price_kr")
plt.xlabel("Area (m²)")
plt.ylabel("Price (kr)")
plt.title("Price vs area")
plt.savefig(DATA / "exercise_seven.png")
