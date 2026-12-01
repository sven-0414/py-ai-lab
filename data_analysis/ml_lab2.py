from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "data/apartments.csv")
churn = pd.read_csv(DATA / "data/churn.csv")

print(apartments.shape)
print(apartments.isna().sum())
print(apartments.head())
print()
print(churn.shape)
print(churn.isna().sum())
print(churn.head())

y = apartments["price_kr"]
X = apartments[
    [
        "area_m2",
        "rooms",
        "floor",
        "year_built",
        "district",
        "distance_center_km",
        "balcony",
        "monthly_fee_kr",
    ]
]
X = pd.get_dummies(X, dtype=int)

print(X.columns)
print(X.shape)

# Exercise 2
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(len(X_train))
print(len(X_test))

# Exercise 3
reg = LinearRegression()
reg.fit(X_train, y_train)

print(reg.score(X_test, y_test))
