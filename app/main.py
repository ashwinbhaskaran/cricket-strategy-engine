from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import logging
import os

# -------------------------------
# Logging Configuration
# -------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# -------------------------------
# Initialize FastAPI App
# -------------------------------
app = FastAPI(
    title="Cricket Strategy Engine API",
    description="Predicts match outcome and win probability based on match situation.",
    version="1.0.0"
)

# -------------------------------
# CORS Configuration (IMPORTANT)
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for now
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Load ML Model Safely
# -------------------------------
MODEL_PATH = os.path.join("models", "match_predictor.pkl")

model = None

if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        logger.info("Model loaded successfully.")
    except Exception as e:
        logger.error(f"Error loading model: {e}")
else:
    logger.error("Model file not found. Check models folder.")

# -------------------------------
# Request Schema
# -------------------------------
class MatchInput(BaseModel):
    overs: float = Field(..., ge=0, le=20, description="Overs completed (0-20)")
    runs: int = Field(..., ge=0, description="Current runs scored")
    wickets: int = Field(..., ge=0, le=10, description="Wickets fallen (0-10)")
    run_rate: float = Field(..., ge=0, description="Current run rate")
    target: int = Field(..., gt=0, description="Target score")


# -------------------------------
# Response Schema
# -------------------------------
class PredictionOutput(BaseModel):
    match_result: str
    win_probability: str


# -------------------------------
# Home Route
# -------------------------------
@app.get("/")
def home():
    return {"message": "Cricket Strategy Engine API is running"}


# -------------------------------
# Prediction Route
# -------------------------------
@app.post("/api/v1/predict", response_model=PredictionOutput)
def predict(match: MatchInput):

    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded properly.")

    logger.info(f"Received input: {match}")

    try:
        # Create DataFrame with proper feature names
        input_data = pd.DataFrame([{
            "overs": match.overs,
            "runs": match.runs,
            "wickets": match.wickets,
            "run_rate": match.run_rate,
            "target": match.target
        }])

        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1]

        logger.info(f"Prediction: {prediction}, Probability: {probability}")

        return {
            "match_result": "Win" if prediction == 1 else "Loss",
            "win_probability": f"{probability * 100:.2f}%"
        }

    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")