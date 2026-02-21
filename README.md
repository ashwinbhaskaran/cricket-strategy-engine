# 🏏 Cricket Strategy Engine

A Machine Learning powered API that predicts cricket match outcomes based on live match parameters.

## 🚀 Features
- Win/Loss prediction
- Win probability calculation
- Input validation
- Error handling
- Logging system
- FastAPI backend

## 📡 API Endpoint

POST `/predict`

Example request:

```json
{
  "overs": 15,
  "runs": 120,
  "wickets": 3,
  "run_rate": 8.0,
  "target": 180
}