import json
import boto3
import pandas as pd
import joblib
import numpy as np
from sklearn.preprocessing import StandardScaler
import os
import pickle

# Global variables to cache model and scaler
model = None
scaler = None

def load_model():
    """Load the model and scaler from S3 or local storage"""
    global model, scaler
    
    if model is None or scaler is None:
        try:
            # Attempt to load from S3 (when deployed on AWS)
            s3 = boto3.client('s3')
            bucket_name = os.environ.get('MODEL_BUCKET_NAME', 'student-dropout-models')
            
            # Load model
            model_obj = s3.get_object(Bucket=bucket_name, Key='xgboost_model.pkl')
            model = pickle.loads(model_obj['Body'].read())
            
            # Load scaler
            scaler_obj = s3.get_object(Bucket=bucket_name, Key='scaler.pkl')
            scaler = pickle.loads(scaler_obj['Body'].read())
            
        except Exception as e:
            print(f"Error loading model from S3: {str(e)}")
            print("Using mock model for demonstration")
            # Use a mock model for demonstration (in case of local testing)
            model = None
            scaler = None

def preprocess_data(df):
    """Preprocess the data, mirroring the training preprocessing pipeline"""
    # Feature engineering
    df['num_clubs'] = df['clubs'].apply(lambda x: len(x.split(',')) if pd.notna(x) else 0)
    df['num_skills'] = df['skills'].apply(lambda x: len(x.split(',')) if pd.notna(x) else 0)
    
    # Calculate average of semester GPAs
    sem_cols = ['sem1_gpa','sem2_gpa','sem3_gpa','sem4_gpa','sem5_gpa','sem6_gpa','sem7_gpa','sem8_gpa']
    df['avg_sem_gpa'] = df[sem_cols].mean(axis=1)
    
    # Binary feature for having backlogs
    df['has_backlogs'] = df['backlogs'].apply(lambda x: 1 if x > 0 else 0)
    
    # Drop columns that were not used in training
    df = df.drop(['clubs', 'skills', 'placement_status', 'placement_domain'], axis=1, errors='ignore')
    
    # One-hot encode categorical columns
    categorical_cols = ['gender','branch','internship_done','internship_domain','alumni_path']
    
    # Process each categorical column
    for col in categorical_cols:
        df = pd.get_dummies(df, columns=[col], prefix=col)
    
    return df

def lambda_handler(event, context):
    """AWS Lambda handler function"""
    try:
        # Load model on first invocation (caching for subsequent calls)
        load_model()
        
        # Parse input data
        body = json.loads(event['body']) if 'body' in event else event
        
        # Convert input to DataFrame
        df = pd.DataFrame([body])
        
        # Preprocess the data
        processed_df = preprocess_data(df)
        
        # For demo purposes, use simple rules when model is not available
        if model is None:
            risk_score = 0
            if df['attendance_'].iloc[0] < 65:
                risk_score += 0.4
            if df['backlogs'].iloc[0] > 2:
                risk_score += 0.4
            if df['average_gpa'].iloc[0] < 6.5:
                risk_score += 0.3
                
            dropout_risk = 1 if risk_score >= 0.5 else 0
            probability = min(risk_score, 1.0)
        else:
            # Scale numerical features
            numerical_cols = ['age','average_gpa','backlogs','attendance_','sem1_gpa','sem2_gpa',
                            'sem3_gpa','sem4_gpa','sem5_gpa','sem6_gpa','sem7_gpa','sem8_gpa',
                            'num_clubs','num_skills','avg_sem_gpa','has_backlogs']
            
            processed_df[numerical_cols] = scaler.transform(processed_df[numerical_cols])
            
            # Make prediction
            dropout_risk = int(model.predict(processed_df)[0])
            probability = model.predict_proba(processed_df)[0][1]
        
        # Determine risk level
        risk_level = "High Risk" if dropout_risk == 1 else "Low Risk"
        
        # Prepare response
        response = {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'dropout_risk': int(dropout_risk),
                'probability': float(probability),
                'risk_level': risk_level
            })
        }
        
        return response
        
    except Exception as e:
        error_response = {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e),
                'dropout_risk': None,
                'probability': None,
                'risk_level': None
            })
        }
        
        return error_response