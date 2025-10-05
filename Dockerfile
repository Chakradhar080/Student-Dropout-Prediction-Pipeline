# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory in container
WORKDIR /app

# Copy only the necessary requirements file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create models directory and copy model files
RUN mkdir -p models
COPY models/xgboost_model.pkl ./models/
COPY models/scaler.pkl ./models/
COPY models/model_columns.pkl ./models/

# Copy the API application code
COPY api/ ./api/

# Expose port 8000 for the FastAPI app
EXPOSE 8000

# Run the application using uvicorn
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]