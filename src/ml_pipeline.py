import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
import xgboost as xgb
import joblib
import mlflow
import mlflow.xgboost
import os
from pathlib import Path

def load_and_clean_data():
    print("Loading and cleaning data...")
    # Get the directory of the current script
    current_dir = Path(__file__).parent
    # Go up one level to the project root, then go to the students.csv file
    data_path = current_dir.parent / "students.csv"
    df = pd.read_csv(data_path)
    
    # Drop irrelevant columns
    df = df.drop(columns=["Student ID", "Name"])
    
    # Standardize column names
    df.columns = (
        df.columns.str.strip()
                  .str.lower()
                  .str.replace(r'[%\\(\\)]', '', regex=True)
                  .str.replace(' ', '_')
    )
    
    # Separate categorical and numeric
    cat_cols = df.select_dtypes(include=['object']).columns
    num_cols = df.select_dtypes(exclude=['object']).columns
    
    # Fill categorical with "Unknown"
    df[cat_cols] = df[cat_cols].fillna("Unknown")
    
    # Fill numeric with median
    for col in num_cols:
        df[col] = df[col].fillna(df[col].median())
    
    # Type enforcement
    df[num_cols] = df[num_cols].apply(pd.to_numeric, errors='coerce')
    df[cat_cols] = df[cat_cols].astype(str)
    
    # Feature engineering
    df['num_clubs'] = df['clubs'].apply(lambda x: len(x.split(',')))
    df['num_skills'] = df['skills'].apply(lambda x: len(x.split(',')))
    
    # Calculate average of semester GPAs
    sem_cols = ['sem1_gpa','sem2_gpa','sem3_gpa','sem4_gpa','sem5_gpa','sem6_gpa','sem7_gpa','sem8_gpa']
    df['avg_sem_gpa'] = df[sem_cols].mean(axis=1)
    
    # Binary feature for having backlogs
    df['has_backlogs'] = df['backlogs'].apply(lambda x: 1 if x > 0 else 0)
    
    # Define target variable based on risk factors - using more nuanced risk criteria
    df['dropout_risk'] = 0
    
    # Higher risk when multiple risk factors are present
    # Condition 1: Low attendance with any backlogs
    condition1 = (df['attendance_'] < 65) & (df['backlogs'] > 0)
    
    # Condition 2: Multiple backlogs with below decent GPA
    condition2 = (df['backlogs'] > 2) & (df['average_gpa'] < 7.0)
    
    # Condition 3: Poor attendance with low GPA
    condition3 = (df['attendance_'] < 70) & (df['average_gpa'] < 6.5)
    
    # Condition 4: Very low GPA alone is high risk
    condition4 = df['average_gpa'] < 6.0
    
    # Combine all conditions
    risk_conditions = condition1 | condition2 | condition3 | condition4
    
    df.loc[risk_conditions, 'dropout_risk'] = 1
    
    return df

def prepare_features(df):
    # Drop columns that XGBoost cannot handle directly
    X = df.drop(['dropout_risk', 'clubs', 'skills', 'placement_status', 'placement_domain'], axis=1)
    
    # One-hot encode categorical columns
    categorical_cols = ['gender','branch','internship_done','internship_domain','alumni_path']
    X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)
    
    # Scale numerical features
    numerical_cols = ['age','average_gpa','backlogs','attendance_','sem1_gpa','sem2_gpa',
                      'sem3_gpa','sem4_gpa','sem5_gpa','sem6_gpa','sem7_gpa','sem8_gpa',
                      'num_clubs','num_skills','avg_sem_gpa','has_backlogs']
    scaler = StandardScaler()
    X[numerical_cols] = scaler.fit_transform(X[numerical_cols])
    
    y = df['dropout_risk']
    
    return X, y, scaler

def train_xgboost_model(X_train, y_train, X_test, y_test):
    # Set up MLflow for experiment tracking
    mlflow.set_experiment("Student_Dropout_Prediction")
    
    with mlflow.start_run():
        # Define model parameters
        params = {
            'random_state': 42,
            'use_label_encoder': False,
            'eval_metric': 'logloss',
            'n_estimators': 200,
            'max_depth': 5,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8
        }
        
        # Create and train model
        xgb_model = xgb.XGBClassifier(**params)
        xgb_model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = xgb_model.predict(X_test)
        y_pred_proba = xgb_model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        
        print("XGBoost Evaluation Results:")
        print("Accuracy:", accuracy)
        print("ROC-AUC:", roc_auc)
        print("\nClassification Report:\n", classification_report(y_test, y_pred))
        print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
        
        # Log parameters, metrics, and model to MLflow
        mlflow.log_param("model_type", "XGBoost")
        for param, value in params.items():
            if param != 'use_label_encoder':  # Skip this as it's deprecated
                mlflow.log_param(param, value)
        
        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("roc_auc", roc_auc)
        
        # Log the model
        mlflow.xgboost.log_model(xgb_model, "model")
        
        return xgb_model

def main():
    print("Starting Student Dropout Risk Prediction Pipeline...")
    
    # Load and clean data
    df = load_and_clean_data()
    
    # Prepare features
    X, y, scaler = prepare_features(df)
    
    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    
    print("Training set shape:", X_train.shape)
    print("Test set shape:", X_test.shape)
    
    # Train model with MLflow tracking
    model = train_xgboost_model(X_train, y_train, X_test, y_test)
    
    # Save the model and scaler
    models_dir = Path(__file__).parent.parent / "models"
    models_dir.mkdir(exist_ok=True)  # Create directory if it doesn't exist
    joblib.dump(model, models_dir / 'xgboost_model.pkl')
    joblib.dump(scaler, models_dir / 'scaler.pkl')
    
    # Save the column names for use in prediction
    joblib.dump(list(X_train.columns), models_dir / 'model_columns.pkl')
    
    print(f"Model saved as '{models_dir / 'xgboost_model.pkl'}'")
    print(f"Scaler saved as '{models_dir / 'scaler.pkl'}'")
    print(f"Column names saved as '{models_dir / 'model_columns.pkl'}'")
    print("MLflow experiment completed.")

if __name__ == "__main__":
    main()