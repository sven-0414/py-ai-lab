from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.datasets import load_digits
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import confusion_matrix, recall_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = Path(__file__).parent
digits = load_digits()
churn = pd.read_csv(DATA / "data/churn.csv")

# Exercise 1
print(digits.data.shape)
print(digits.target[:10])
print(churn.shape)

# plt.imshow(digits.images[0], cmap="Greys")
# plt.show()

# Exercise 2
X = digits.data
y = digits.target

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

logreg = LogisticRegression(max_iter=5000)
logreg.fit(X_train, y_train)

print(logreg.score(X_test, y_test))

# Exercise 3
X_train_scaled = X_train / 16
X_test_scaled = X_test / 16

mlp = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
mlp.fit(X_train_scaled, y_train)

print(mlp.score(X_test_scaled, y_test))

# ------- Trying to get a view on the data we've been working with -----
# first_image = X_test[0]

# print(first_image.reshape(8, 8))
# print("Real digit:", y_test[0])
# print("Network guess:", mlp.predict(X_test_scaled[:1])[0])
# print(mlp.predict_proba(X_test_scaled[:1]).round(3))

# ----------------------------------------------------------------------
# Exercise 4
predictions = mlp.predict(X_test_scaled)

cm = confusion_matrix(y_test, predictions)
cm_table = pd.DataFrame(cm)
cm_table.index.name = "real"
cm_table.columns.name = "guess"

print(cm_table)

# The network mixes up 1 and 8 the most
# Slso guessed 4 for one 0, and 8 for one 6 one time each

# Exercise 5
for sizes in [(5,), (20,), (100,), (100, 50)]:
    net = MLPClassifier(hidden_layer_sizes=sizes, max_iter=1000, random_state=42)
    net.fit(X_train_scaled, y_train)
    print(sizes, net.score(X_test_scaled, y_test))

# Exercise 6

print(mlp.n_iter_)
plt.plot(mlp.loss_curve_)
plt.xlabel("epoch")
plt.ylabel("loss")
plt.show()

# The loss decreases fast at the start and then flattens out.
# The network trained for 353 epochs.

# Exercise 7
predictions = mlp.predict(X_test_scaled)

wrong_indices = (predictions != y_test).nonzero()[0]
first_wrong = wrong_indices[0]

print("Real digit:", y_test[first_wrong])
print("Network guess:", predictions[first_wrong])

plt.imshow(X_test[first_wrong].reshape(8, 8), cmap="Greys")
plt.show()
# Would you have guessed right? Maybe not.

# Exercise 8

Xc = churn.drop(columns=["customer_id", "churned"])
yc = churn["churned"]

Xc_train, Xc_test, yc_train, yc_test = train_test_split(
    Xc, yc, test_size=0.2, random_state=42, stratify=yc
)

plain = MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
plain.fit(Xc_train, yc_train)
plain_predictions = plain.predict(Xc_test)

scaled = make_pipeline(
    StandardScaler(),
    MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42),
)
scaled.fit(Xc_train, yc_train)
scaled_predictions = scaled.predict(Xc_test)

print(
    "No scaling: accuracy",
    round(plain.score(Xc_test, yc_test), 3),
    "recall",
    round(recall_score(yc_test, plain_predictions), 3),
)
print(
    "Scaling:    accuracy",
    round(scaled.score(Xc_test, yc_test), 3),
    "recall",
    round(recall_score(yc_test, scaled_predictions), 3),
)
# Accuracy stays the same, recall doubles.

# Exercise 9

logreg_plain = LogisticRegression(max_iter=1000)
logreg_plain.fit(Xc_train, yc_train)

logreg_scaled = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
logreg_scaled.fit(Xc_train, yc_train)

print()
print(
    "Logistic regression, no scaling: accuracy",
    round(logreg_plain.score(Xc_test, yc_test), 3),
    "recall",
    round(recall_score(yc_test, logreg_plain.predict(Xc_test)), 3),
)
print(
    "Logistic regression, scaling:    accuracy",
    round(logreg_scaled.score(Xc_test, yc_test), 3),
    "recall",
    round(recall_score(yc_test, logreg_scaled.predict(Xc_test)), 3),
)

# The result seems to be the same, differeces so small it could be random.
# Logistic regression is preferable since it's a simpler model and the dataset is small and not very complex.

# Exercise 10
apartments = pd.read_csv(DATA / "data/apartments.csv")

ya = apartments["price_kr"]
Xa = pd.get_dummies(apartments.drop(columns=["price_kr"]), dtype=int)

Xa_train, Xa_test, ya_train, ya_test = train_test_split(
    Xa, ya, test_size=0.2, random_state=42
)

linear = LinearRegression()
linear.fit(Xa_train, ya_train)

mlp_reg = make_pipeline(
    StandardScaler(),
    MLPRegressor(hidden_layer_sizes=(50, 50), max_iter=5000, random_state=42),
)
mlp_reg.fit(Xa_train, ya_train)

mlp_reg_y = TransformedTargetRegressor(
    regressor=make_pipeline(
        StandardScaler(),
        MLPRegressor(hidden_layer_sizes=(50, 50), max_iter=5000, random_state=42),
    ),
    transformer=StandardScaler(),
)
mlp_reg_y.fit(Xa_train, ya_train)

print()
print("LinearRegression:", round(linear.score(Xa_test, ya_test), 3))
print("MLPRegressor:", round(mlp_reg.score(Xa_test, ya_test), 3))
print("MLPRegressor, y scaled:", round(mlp_reg_y.score(Xa_test, ya_test), 3))
