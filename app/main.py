from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib
import numpy as np
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Initialize FastAPI app
app = FastAPI(title="Cricket Strategy Engine API")

# Load trained ML model
model = joblib.load("models/match_predictor.pkl")
logging.info("Model loaded successfully.")


class MatchInput(BaseModel):
    overs: float = Field(..., ge=0, le=20, description="Overs completed (0-20)")
    runs: int = Field(..., ge=0, description="Current runs scored")
    wickets: int = Field(..., ge=0, le=10, description="Wickets fallen (0-10)")
    run_rate: float = Field(..., ge=0, description="Current run rate")
    target: int = Field(..., gt=0, description="Target score")


@app.get("/")
def home():
    logging.info("Health check endpoint called.")
    return {"message": "Cricket Strategy Engine API is running"}


@app.post("/predict")
def predict(match: MatchInput):

    try:
        logging.info(f"Prediction request received: {match.dict()}")

        input_data = np.array([[
            match.overs,
            match.runs,
            match.wickets,
            match.run_rate,
            match.target
        ]])

        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1] * 100

        result = "Win" if prediction == 1 else "Loss"

        logging.info(f"Prediction result: {result}, Probability: {round(probability, 2)}")

        return {
            "prediction": result,
            "win_probability": round(probability, 2)
        }

    except Exception as e:
        logging.error(f"Prediction failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(e)}"
        )