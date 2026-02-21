import joblib
import numpy as np

model = joblib.load("models/match_predictor.pkl")

def make_prediction(match):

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

    return result, round(probability, 2)