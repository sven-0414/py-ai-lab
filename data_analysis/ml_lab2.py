from pathlib import Path
import pandas as pd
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
