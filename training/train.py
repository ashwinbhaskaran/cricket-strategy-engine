import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

print("Loading dataset...")

# Load dataset
data = pd.read_csv("data/match_data.csv")

# Convert result column to numeric
data["result"] = data["result"].map({"loss": 0, "win": 1})

# Features (X) and Target (y)
X = data[["overs", "runs", "wickets", "run_rate", "target"]]
y = data["result"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Training model...")

# Create model
model = RandomForestClassifier()

# Train model
model.fit(X_train, y_train)

# Predictions
predictions = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, predictions)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Save model
joblib.dump(model, "models/match_predictor.pkl")

print("Model saved successfully!")