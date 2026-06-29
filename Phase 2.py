import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

import joblib

# -----------------------------
# 1. Load Dataset
# -----------------------------
path = "C:/Users/Admin/OneDrive/Desktop/P1/final_dataset.csv"
df = pd.read_csv(path)

print("Dataset loaded")
print(df.head())

# -----------------------------
# 2. Check Data
# -----------------------------
print("\nShape:", df.shape)
print("\nLabel distribution:\n", df["label"].value_counts())

# -----------------------------
# 3. Feature Engineering (IMPORTANT)
# -----------------------------
# Unbalance already present? If not, create again
df["v_unbalance"] = df[["Vrms_a", "Vrms_b", "Vrms_c"]].max(axis=1) - df[["Vrms_a", "Vrms_b", "Vrms_c"]].min(axis=1)
df["i_unbalance"] = df[["Irms_a", "Irms_b", "Irms_c"]].max(axis=1) - df[["Irms_a", "Irms_b", "Irms_c"]].min(axis=1)

# -----------------------------
# 4. Features & Target
# -----------------------------
X = df[[
    "Vrms_a", "Vrms_b", "Vrms_c",
    "Irms_a", "Irms_b", "Irms_c",
    "v_unbalance", "i_unbalance"
]]

y = df["label"]

# -----------------------------
# 5. Train-Test Split
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------
# 6. Train Model
# -----------------------------
model = RandomForestClassifier(
    n_estimators=150,
    random_state=42
)

model.fit(X_train, y_train)

print("\nModel training completed")

# -----------------------------
# 7. Evaluation
# -----------------------------
y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# -----------------------------
# 8. Save Model
# -----------------------------
model_path = "C:/Users/Admin/OneDrive/Desktop/P1/fault_model_multiclass.pkl"
joblib.dump(model, model_path)

print("\nModel saved at:", model_path)