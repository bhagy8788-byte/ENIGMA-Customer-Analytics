
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import TransformedTargetRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "datasets" / "cleaned_customer_data (1).csv"

OUTPUT_DIR = BASE_DIR / "outputs"
MODEL_DIR = OUTPUT_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD DATA
# ==========================================

print("\n" + "=" * 60)
print("       ENIGMA - CUSTOMER SPENDING PREDICTION")
print("=" * 60)

df = pd.read_csv(DATA_PATH)

print("\nDataset loaded successfully!")
print("Total customers:", len(df))


# ==========================================
# 3. SELECT FEATURES AND TARGET
# ==========================================

features = ["Y1", "Y2", "Y3", "Y4", "Y5"]
target = "Y6"

required_columns = features + [target]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# Convert spending columns into numeric values
for col in required_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove rows without a valid target
df = df.dropna(subset=[target]).copy()

# Spending should not be negative
if (df[target] < 0).any():
    raise ValueError("Negative Y6 spending values found. Check the dataset.")

X = df[features].copy()
y = df[target].copy()

# Keep customer IDs for the prediction report
customer_ids = df["idcustomer"].copy() if "idcustomer" in df.columns else pd.Series(df.index, index=df.index)

print("\nInput features:", features)
print("Prediction target:", target)
print("Customers available for modelling:", len(df))


# ==========================================
# 4. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTraining customers:", len(X_train))
print("Testing customers:", len(X_test))


# ==========================================
# 5. BASELINE MODEL
# ==========================================

baseline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", DummyRegressor(strategy="median"))
])

baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)


# ==========================================
# 6. RANDOM FOREST MODEL
# ==========================================

random_forest = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1
    ))
])

# Log transformation helps reduce the influence of
# extremely high spending values during training.
model = TransformedTargetRegressor(
    regressor=random_forest,
    func=np.log1p,
    inverse_func=np.expm1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

# Spending predictions cannot be negative
predictions = np.maximum(predictions, 0)


# ==========================================
# 7. MODEL EVALUATION
# ==========================================

def evaluate_model(actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    r2 = r2_score(actual, predicted)

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2 Score": r2
    }


baseline_results = evaluate_model(
    y_test,
    baseline_predictions
)

model_results = evaluate_model(
    y_test,
    predictions
)

print("\n" + "=" * 60)
print("MODEL PERFORMANCE COMPARISON")
print("=" * 60)

results = pd.DataFrame(
    [baseline_results, model_results],
    index=["Median Baseline", "Random Forest"]
)

print(results.round(2))


# ==========================================
# 8. FEATURE IMPORTANCE
# ==========================================

trained_forest = model.regressor_.named_steps["model"]

importance = pd.DataFrame({
    "Feature": features,
    "Importance": trained_forest.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\n" + "=" * 60)
print("FEATURE IMPORTANCE")
print("=" * 60)

print(importance.round(4).to_string(index=False))


# ==========================================
# 9. SAVE PREDICTIONS
# ==========================================

prediction_report = pd.DataFrame({
    "Customer_ID": customer_ids.loc[X_test.index].values,
    "Actual_Y6_Spending": y_test.values,
    "Predicted_Y6_Spending": predictions
})

prediction_report["Prediction_Error"] = (
    prediction_report["Actual_Y6_Spending"]
    - prediction_report["Predicted_Y6_Spending"]
)

prediction_report.to_csv(
    OUTPUT_DIR / "customer_spending_predictions.csv",
    index=False
)


# ==========================================
# 10. SAVE MODEL AND RESULTS
# ==========================================

joblib.dump(
    model,
    MODEL_DIR / "customer_spending_model.pkl"
)

results.to_csv(
    OUTPUT_DIR / "spending_model_evaluation.csv"
)

importance.to_csv(
    OUTPUT_DIR / "spending_feature_importance.csv",
    index=False
)


# ==========================================
# 11. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("MODEL TRAINING COMPLETED")
print("=" * 60)

print("\nRandom Forest MAE: ₹", round(model_results["MAE"], 2))
print("Random Forest RMSE: ₹", round(model_results["RMSE"], 2))
print("Random Forest R2 Score:", round(model_results["R2 Score"], 4))

if model_results["MAE"] < baseline_results["MAE"]:
    print("\nRandom Forest improved on the baseline MAE.")
else:
    print("\nRandom Forest did not improve on baseline MAE.")
    print("The model needs further investigation.")

print("\nFiles saved:")
print("- outputs/models/customer_spending_model.pkl")
print("- outputs/customer_spending_predictions.csv")
print("- outputs/spending_model_evaluation.csv")
print("- outputs/spending_feature_importance.csv")

print("\nENIGMA prediction module finished successfully!")
