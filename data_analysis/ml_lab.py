from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn
from sklearn.linear_model import LinearRegression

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

# Exercise 8
x = df[["area_m2"]]
y = df["price_kr"]

model = LinearRegression()
model.fit(x, y)

print(f"koefficient: {model.coef_[0]:.0f} kr")
print(f"intercept: {model.intercept_:.0f} kr")

# Exercise 9 predict the price of a 70 m² apartment

new_apartment = pd.DataFrame({"area_m2": [70]})
prediction = model.predict(new_apartment)
print(
    f"The predicted price of a 70 m² apartment is about {prediction[0] / 1_000_000:.1f} million SEK"  # I two significant figures should be enough here.
)

# Exercise 10
new_apartments = pd.DataFrame({"area_m2": [30, 70, 120]})
predictions = model.predict(new_apartments)

print(predictions.round())
print((predictions[2] - predictions[1]).round())
print((model.coef_[0] * 50).round())
# Yes, the the difference between the prices of the apartments match the coefficient exactly.

# Exercise 11
x = df[["area_m2", "distance_center_km"]]
y = df["price_kr"]

model_2 = LinearRegression()
model_2.fit(x, y)

two_apartments = pd.DataFrame(
    {
        "area_m2": [70, 70],
        "distance_center_km": [1, 8],
    }
)

predictions_2 = model_2.predict(two_apartments)
difference = predictions_2[0] - predictions_2[1]

print(f"1 km from the centre: {predictions_2[0]:.0f} kr")
print(f"8 km from the centre: {predictions_2[1]:.0f} kr")
print(f"Difference: {difference:.0f} kr")
