import pytest
import requests
import subprocess
import time
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_api_health():
    """Test the health endpoint of the API"""
    # Assuming the API is running on localhost:8000
    try:
        response = requests.get("http://127.0.0.1:8000/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
    except requests.exceptions.ConnectionError:
        pytest.skip("API server is not running, skipping health test")

def test_api_root():
    """Test the root endpoint of the API"""
    try:
        response = requests.get("http://127.0.0.1:8000/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Student Dropout Risk Prediction API" in data["message"]
    except requests.exceptions.ConnectionError:
        pytest.skip("API server is not running, skipping root test")

def test_prediction():
    """Test the prediction endpoint of the API"""
    test_data = {
        "average_gpa": 7.5,
        "backlogs": 0.0,
        "attendance_": 85.0
    }
    
    try:
        response = requests.post("http://127.0.0.1:8000/predict", json=test_data)
        assert response.status_code == 200
        data = response.json()
        assert "dropout_risk" in data
        assert "probability" in data
        assert "risk_level" in data
        assert data["dropout_risk"] in [0, 1]
        assert 0.0 <= data["probability"] <= 1.0
        assert data["risk_level"] in ["Low Risk", "Medium Risk", "High Risk"]
    except requests.exceptions.ConnectionError:
        pytest.skip("API server is not running, skipping prediction test")

if __name__ == "__main__":
    pytest.main([__file__])