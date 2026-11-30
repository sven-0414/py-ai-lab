from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn

DATA = Path(__file__).parent
df = pd.read_csv(DATA / "data/apartments.csv")

print(sklearn.__version__)
print(pd.__version__)
