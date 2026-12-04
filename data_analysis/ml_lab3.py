from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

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
