from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import pandas as pd
import joblib
import numpy as np
from sklearn.preprocessing import StandardScaler
import os

# Initialize FastAPI app
app = FastAPI(title="Student Dropout Risk Prediction API",
              description="API to predict student dropout risk using XGBoost model",
              version="1.0.0")

# Add CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Define input model for request body - simplified to only core risk factors
class StudentData(BaseModel):
    average_gpa: float
    backlogs: float
    attendance_: float

# Define response model
class PredictionResponse(BaseModel):
    dropout_risk: int
    probability: float
    risk_level: str

# Load the trained model, scaler, and column names
import os
from pathlib import Path

# Get the directory of the current script
current_dir = Path(__file__).parent
# Go up one level to the project root, then to the models directory
model_path = current_dir.parent / "models" / "xgboost_model.pkl"
scaler_path = current_dir.parent / "models" / "scaler.pkl"
columns_path = current_dir.parent / "models" / "model_columns.pkl"

# Check if model files exist
if model_path.exists() and scaler_path.exists() and columns_path.exists():
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    model_columns = joblib.load(columns_path)
    print("Model, scaler, and column names loaded successfully")
else:
    print("Model files not found. Using a mock model for demonstration.")
    # For demonstration purposes, let's create a simple mock response
    model = None
    scaler = None
    model_columns = None

# Since we're using a simplified approach with only three core parameters,
# we don't need the full preprocessing pipeline anymore

@app.get("/")
def read_root():
    return {"message": "Student Dropout Risk Prediction API", 
            "description": "This API predicts the risk of student dropout based on academic and demographic features"}

@app.post("/predict", response_model=PredictionResponse)
def predict_dropout_risk(student_data: StudentData):
    try:
        # For simplified prediction using only core factors, use direct risk calculation
        average_gpa = student_data.average_gpa
        backlogs = student_data.backlogs
        attendance = student_data.attendance_
        
        # Calculate risk score based on the three core indicators
        risk_score = 0.0
        
        # Attendance risk (weight: 0.4)
        if attendance < 60:
            risk_score += 0.4
        elif attendance < 70:
            risk_score += 0.3
        elif attendance < 80:
            risk_score += 0.15
        elif attendance < 90:
            risk_score += 0.05
        # attendance >= 90: no risk addition
        
        # Backlog risk (weight: 0.3)
        if backlogs > 2:
            risk_score += 0.3
        elif backlogs == 2:
            risk_score += 0.2
        elif backlogs == 1:
            risk_score += 0.15
        # backlogs == 0: no risk addition
        
        # GPA risk (weight: 0.3)
        if average_gpa < 6.0:
            risk_score += 0.3
        elif average_gpa < 6.5:
            risk_score += 0.25
        elif average_gpa < 7.0:
            risk_score += 0.15
        elif average_gpa < 7.5:
            risk_score += 0.05
        # average_gpa >= 7.5: no risk addition
        
        # Determine dropout risk based on risk score
        # For simplified prediction, we use the risk score directly
        # High risk if risk score >= 0.5 (meaning at least two high risk factors)
        dropout_risk = 1 if risk_score >= 0.5 else 0
        
        # Convert risk score to probability-like value (0-1 range)
        probability = min(risk_score, 1.0)
        
        # Determine risk level based on risk score
        if risk_score < 0.25:
            risk_level = "Low Risk"
        elif risk_score < 0.65:
            risk_level = "Medium Risk"
        else:
            risk_level = "High Risk"
        
        return {
            "dropout_risk": dropout_risk,
            "probability": float(probability),
            "risk_level": risk_level
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during prediction: {str(e)}")

# The determine_risk_level function has been replaced with direct calculation in the prediction endpoint

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

# Run the app with uvicorn if this file is executed directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)