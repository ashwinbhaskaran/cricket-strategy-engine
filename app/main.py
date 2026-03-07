from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import logging
import os

# --------------------------------
# Logging Configuration
# --------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# --------------------------------
# Initialize FastAPI App
# --------------------------------
app = FastAPI(
    title="Cricket Strategy Engine API",
    description="Predicts match outcome and win probability based on match situation.",
    version="1.2.0"
)

# --------------------------------
# CORS Configuration
# --------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------
# Load ML Model
# --------------------------------
MODEL_PATH = os.path.join("models", "match_predictor.pkl")

model = None

if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        logger.info("✅ Model loaded successfully.")
    except Exception as e:
        logger.error(f"❌ Error loading model: {e}")
else:
    logger.error("❌ Model file not found. Check models folder.")


# --------------------------------
# Request Schema
# --------------------------------
class MatchInput(BaseModel):
    overs: float = Field(..., ge=0, le=20)
    runs: int = Field(..., ge=0)
    wickets: int = Field(..., ge=0, le=10)
    run_rate: float = Field(..., ge=0)
    target: int = Field(..., gt=0)


# --------------------------------
# Response Schema
# --------------------------------
class PredictionOutput(BaseModel):
    match_result: str
    win_probability: float
    model: str


# --------------------------------
# Home Route
# --------------------------------
@app.get("/")
def home():
    return {
        "message": "Cricket Strategy Engine API is running",
        "version": "1.2.0"
    }


# --------------------------------
# Health Check Endpoint
# --------------------------------
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Cricket Strategy Engine API"
    }


# --------------------------------
# Model Info Endpoint
# --------------------------------
@app.get("/model-info")
def model_info():
    return {
        "model": "RandomForestClassifier",
        "features": [
            "overs",
            "runs",
            "wickets",
            "run_rate",
            "target"
        ],
        "description": "Predicts probability of batting team winning the chase"
    }


# --------------------------------
# Feature Importance Endpoint
# --------------------------------
@app.get("/feature-importance")
def feature_importance():

    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    try:

        importance = model.feature_importances_

        features = [
            "overs",
            "runs",
            "wickets",
            "run_rate",
            "target"
        ]

        result = {}

        for feature, score in zip(features, importance):
            result[feature] = round(score * 100, 2)

        return {
            "feature_importance": result
        }

    except Exception as e:
        logger.error(f"Feature importance error: {e}")
        raise HTTPException(status_code=500, detail="Could not compute feature importance")


# --------------------------------
# Prediction Endpoint
# --------------------------------
@app.post("/api/v1/predict", response_model=PredictionOutput)
def predict(match: MatchInput):

    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded properly.")

    logger.info(f"📥 Prediction request: {match}")

    try:
        input_data = pd.DataFrame([{
            "overs": match.overs,
            "runs": match.runs,
            "wickets": match.wickets,
            "run_rate": match.run_rate,
            "target": match.target
        }])

        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1]

        logger.info(f"📊 Prediction: {prediction}, Probability: {probability}")

        return {
            "match_result": "Win" if prediction == 1 else "Loss",
            "win_probability": round(probability * 100, 2),
            "model": "RandomForest"
        }

    except Exception as e:
        logger.error(f"❌ Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")