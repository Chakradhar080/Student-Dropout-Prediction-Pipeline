"""
MLflow Configuration for Student Dropout Risk Prediction
Contains configuration settings for MLflow tracking
"""
import mlflow
import os
from pathlib import Path

# Set up MLflow tracking configuration
def setup_mlflow():
    # Set the tracking URI - can be local or remote server
    mlflow.set_tracking_uri("file:./mlruns")  # Local tracking
    
    # Set experiment name
    experiment_name = "Student_Dropout_Prediction"
    
    # Get or create experiment
    experiment = mlflow.get_experiment_by_name(experiment_name)
    if experiment is None:
        mlflow.create_experiment(experiment_name)
        experiment = mlflow.get_experiment_by_name(experiment_name)
    
    mlflow.set_experiment(experiment_name)
    
    print(f"MLflow configured with experiment: {experiment_name}")
    
    return experiment_name

# Configuration for model registry
def setup_model_registry():
    # Configuration for model registry (if using a remote registry)
    registry_uri = os.getenv("MLFLOW_REGISTRY_URI", "sqlite:///mlflow_registry.db")
    mlflow.set_registry_uri(registry_uri)
    print(f"Model registry configured at: {registry_uri}")

if __name__ == "__main__":
    setup_mlflow()
    setup_model_registry()