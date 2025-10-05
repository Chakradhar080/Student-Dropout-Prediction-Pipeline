# Student Dropout Risk Prediction - End-to-End ML Pipeline

This project implements a complete end-to-end machine learning pipeline to predict student dropout risk in colleges using XGBoost model with MLflow tracking, FastAPI deployment, Docker containerization, and a Streamlit frontend for interaction.

## 🚀 Features

- **Machine Learning Model**: XGBoost classifier for accurate dropout risk prediction
- **Risk Assessment Logic**: Sophisticated algorithm based on three core academic indicators:
  - **Attendance** (< 65% = High Risk)
  - **Backlogs** (> 2 = High Risk)  
  - **Average GPA** (< 6.5 = High Risk)
- **FastAPI Backend**: RESTful API with comprehensive error handling and input validation
- **Streamlit Frontend**: Interactive web interface for real-time risk assessment
- **Docker Containerization**: Easy deployment and scaling
- **MLflow Tracking**: Comprehensive experiment tracking and model management

## 📋 Project Structure

```
E2E MLPL/
├── README.md                       # This file
├── requirements.txt                # Python dependencies
├── requirements-dev.txt            # Development dependencies
├── setup.py                        # Package setup file
├── Dockerfile                      # Docker configuration for API backend
├── .dockerignore                   # Files to exclude from Docker build
├── main.py                         # Main application entry point
├── streamlit_app.py                # Streamlit frontend application
├── api/                            # API application
│   ├── __init__.py
│   └── app.py                      # FastAPI application
├── src/                            # Source code
│   ├── __init__.py
│   ├── ml_pipeline.py              # ML pipeline with MLflow tracking
│   ├── clean_pipeline.py           # Clean version of ML pipeline
│   └── mlflow_config.py            # MLflow configuration
├── tests/                          # Test files
│   ├── __init__.py
│   └── test_api.py                 # API testing script
└── E2E_MLPL.ipynb                  # Original notebook with EDA and model training
```

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Docker (optional, for containerized deployment)

### Local Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd E2E MLPL
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Train the model:
```bash
python -m src.ml_pipeline
```

4. Start the API server:
```bash
python -m uvicorn api.app:app --reload --port 8000
```

5. In a separate terminal, start the Streamlit frontend:
```bash
streamlit run streamlit_app.py
```

### Docker Deployment

1. Build the Docker image:
```bash
docker build -t student-dropout-api .
```

2. Run the container:
```bash
docker run -p 8000:8000 student-dropout-api
```

3. Run the Streamlit frontend locally to interact with the API:
```bash
streamlit run streamlit_app.py
```

## 📊 API Endpoints

- `GET /` - Root endpoint with API information
- `POST /predict` - Prediction endpoint
- `GET /health` - Health check

### API Request Format:
```json
{
  "average_gpa": 7.5,
  "backlogs": 0.0,
  "attendance_": 85.0
}
```

### API Response Format:
```json
{
  "dropout_risk": 0,
  "probability": 0.15,
  "risk_level": "Low Risk"
}
```

## 🎨 Frontend Application

The Streamlit-based frontend provides:
- Interactive web interface working on desktop and mobile devices
- Real-time risk assessment based on student data
- Visual risk indicators with color-coded risk levels
- Individual risk factor analysis
- Personalized recommendations based on risk level
- Simple form with validation and guidance

## 🧠 Model Architecture

### Data Preprocessing
- Clean and standardize column names
- Handle missing values
- Create engineered features:
  - Number of clubs joined
  - Number of skills
  - Average semester GPA
  - Backlog indicator (binary)

### Feature Engineering
- One-hot encoding for categorical variables
- Standardization of numerical features
- Risk-based target variable creation

### Model Training
- XGBoost classifier with optimized hyperparameters
- Stratified train-test split (70-30)
- Model evaluation with accuracy, ROC-AUC, precision, recall, and F1-score
- MLflow experiment tracking

## 📈 Model Performance

- **Accuracy**: ~99.5%
- **ROC-AUC**: ~99.99%
- **Precision**: 98% (Class 1)
- **Recall**: 100% (Class 1)
- **F1-Score**: 99% (Class 1)

## 🎯 Risk Assessment Logic

The system implements a sophisticated risk assessment algorithm based on three core academic indicators:

### Core Risk Factors:
1. **Attendance** (< 65% = High Risk)
2. **Backlogs** (> 2 = High Risk)  
3. **Average GPA** (< 6.5 = High Risk)

### Detailed Risk Scoring:
- **Attendance Component (40% weight)**:
  - < 60% attendance: High Risk
  - 60-69% attendance: Medium Risk
  - ≥ 70% attendance: Low Risk

- **Backlogs Component (30% weight)**:
  - > 2 backlogs: High Risk
  - 1-2 backlogs: Medium Risk
  - 0 backlogs: Low Risk

- **GPA Component (30% weight)**:
  - < 6.0 GPA: High Risk
  - 6.0-6.9 GPA: Medium Risk
  - ≥ 7.0 GPA: Low Risk

### Risk Levels:
- **Low Risk** (Score < 0.25): Stable academic performance, regular attendance
- **Medium Risk** (Score 0.25-0.64): Some academic challenges, may need support
- **High Risk** (Score ≥ 0.65): Significant academic difficulties, immediate intervention needed

## 🛠️ Architecture Benefits

### Scalability
- Containerized with Docker for easy deployment
- RESTful API design for easy integration
- Streamlit frontend for immediate user interaction

### Maintainability
- Clean, modular code structure
- Comprehensive logging
- Parameterized configurations

### Performance
- Optimized XGBoost model
- Fast inference time
- Efficient preprocessing pipeline

## 🧪 Testing

Run the tests to verify the API functionality:
```bash
python -m pytest tests/
```

## 🚨 Security Considerations

- Input validation for all API parameters
- Rate limiting for API endpoints
- Secure model storage
- IAM roles with minimal necessary permissions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:
1. Check that all required Python packages are installed
2. Ensure the API server is running before using the frontend
3. Verify that required ports (8000 for API, 8501 for Streamlit) are not in use
4. Review the logs for any error messages

For additional support, feel free to open an issue in the repository.