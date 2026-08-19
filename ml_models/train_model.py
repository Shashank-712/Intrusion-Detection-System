import pandas as pd

from sklearn.ensemble import IsolationForest

import joblib


# LOAD DATASET
df = pd.read_csv(
    'traffic_dataset.csv'
)

# FEATURES
X = df[[
    'packet_count',
    'unique_ports',
    'syn_count'
]]

# TRAIN MODEL
model = IsolationForest(

    contamination=0.1,

    random_state=42
)

model.fit(X)

# SAVE MODEL
joblib.dump(
    model,
    'ids_model.pkl'
)

print("ML model trained successfully.")