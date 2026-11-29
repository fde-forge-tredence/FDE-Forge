"""One attention step for the token "fell", the same numbers as Guided lab 1 on the Transformers page.

Run:  python extras/attention_by_hand.py
Then select lines 13 to 17 and type in Copilot Chat: Explain the selected code line by line.
"""

import numpy as np

query = np.array([1.0, 1.0])  # what "fell" is looking for
keys = np.array([[1.0, 0.0], [2.0, 1.0], [0.0, 1.0]])  # Store, sales, fell
values = np.array([[0.0, 1.0], [4.0, 0.0], [1.0, 2.0]])  # what each word passes on

scores = keys @ query  # 1. dot product: how well each key matches the query
scaled = scores / np.sqrt(len(query))  # 2. divide by the square root of the length (2)
exps = np.exp(scaled)  # 3. e to the power of each score: all positive
weights = exps / exps.sum()  # 4. softmax: weights that add up to 1
output = weights @ values  # 5. mix the values using the weights

for name, s, w in zip(["Store", "sales", "fell"], scaled, weights, strict=True):
    print(f"{name:6} scaled score {s:.3f}  weight {w:.3f}")
print("new vector for 'fell':", output.round(3))
