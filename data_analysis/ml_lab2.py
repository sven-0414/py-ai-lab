from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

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

# Exercise 4
coefficients = pd.Series(reg.coef_, index=X.columns)

print(coefficients.round(0))

print(apartments["balcony"].describe())

# Exercise 5
new_apartment = pd.DataFrame(
    [
        {
            "area_m2": 65,
            "rooms": 3,
            "floor": 2,
            "year_built": 1995,
            "distance_center_km": 1.8,
            "balcony": 1,
            "monthly_fee_kr": 3500,
            "district_Centrum": 0,
            "district_Eriksberg": 0,
            "district_Gottsunda": 0,
            "district_Luthagen": 1,
            "district_Sävja": 0,
        }
    ],
    columns=X.columns,
)

predicted_price = reg.predict(new_apartment)
print()
print(f"Predicted price: {round(predicted_price[0])} kr.")
print()

# Exercise 6
print(churn["churned"].value_counts())

# Exercise 7
Xc = churn.drop(columns=["customer_id", "churned"])
yc = churn["churned"]

Xc_train, Xc_test, yc_train, yc_test = train_test_split(
    Xc, yc, test_size=0.2, random_state=42, stratify=yc
)

logreg = LogisticRegression(max_iter=1000)
logreg.fit(Xc_train, yc_train)

print(logreg.score(Xc_test, yc_test))

# Exercise 8
first_five = Xc_test.head(5)

probabilities = logreg.predict_proba(first_five)
predictions = logreg.predict(first_five)

results = pd.DataFrame(probabilities, columns=["stay", "churn"])
results["prediction"] = predictions

print(results.round(3))

# Excersise 9
tree = DecisionTreeClassifier(max_depth=3, random_state=42)
tree.fit(Xc_train, yc_train)

print()
print("Logistic regression:", logreg.score(Xc_test, yc_test))
print("Decision tree:", tree.score(Xc_test, yc_test))
print()

# Excersise 10
print(export_text(tree, feature_names=list(Xc.columns)))
# The tree asks first about days_since_last_order.
# It makes sense: a customer who has not ordered for a long time is likely to leave.

# Excersise 11
cluster_features = churn[["orders_last_year", "avg_order_value"]]

scaler = StandardScaler()
scaled = scaler.fit_transform(cluster_features)

kmeans = KMeans(n_clusters=3, n_init=10, random_state=42)
churn["group"] = kmeans.fit_predict(scaled)

print(churn["group"].value_counts())
print(
    churn.groupby("group")[["orders_last_year", "avg_order_value", "churned"]]
    .mean()
    .round(2)
)

# Excersise 12
print()
for k in [1, 5, 15]:
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(Xc_train, yc_train)
    print("k =", k, ":", knn.score(Xc_test, yc_test))

scaler_knn = StandardScaler()
Xc_train_scaled = scaler_knn.fit_transform(Xc_train)
Xc_test_scaled = scaler_knn.transform(Xc_test)

print()
for k in [1, 5, 15]:
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(Xc_train_scaled, yc_train)
    print("scaled, k =", k, ":", knn.score(Xc_test_scaled, yc_test))
