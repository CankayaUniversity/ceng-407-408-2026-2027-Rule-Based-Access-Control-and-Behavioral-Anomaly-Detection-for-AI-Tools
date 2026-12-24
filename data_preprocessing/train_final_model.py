from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from preprocessing import X_train, X_test, y_train, y_test
from feature_engineering import add_engineered_features


# Define model directory
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

# Apply feature engineering
train_data = add_engineered_features(X_train)
test_data = add_engineered_features(X_test)

# Selected features from Experiment 10
selected_features = [
    "calls_per_session",
    "api_access_uniqueness",
    "inter_api_access_duration(sec)",
    "vsession_duration(min)"
]

# Select model inputs
X_train_final = train_data[selected_features]
X_test_final = test_data[selected_features]

print("\n--- Selected Features ---")
print(selected_features)

print("\nTraining shape:", X_train_final.shape)
print("Testing shape:", X_test_final.shape)

# Initialize Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)

# Train model
model.fit(X_train_final, y_train)

# Predict API test data
y_pred = model.predict(X_test_final)

# Evaluate model
print("\n--- Final Random Forest - API Test Results ---")

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, digits=4))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test,
    y_pred,
    labels=["normal", "outlier"]
))

# Feature importance
importance = pd.DataFrame({
    "Feature": selected_features,
    "Importance": model.feature_importances_
}).sort_values(by="Importance", ascending=False)

print("\n--- Feature Importance ---")
print(importance.to_string(index=False))

# Save trained model
joblib.dump(model, MODEL_DIR / "random_forest.joblib")

print("\nModel saved successfully.")