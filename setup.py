from setuptools import setup, find_packages

setup(
    name="student-dropout-prediction",
    version="1.0.0",
    description="A machine learning pipeline to predict student dropout risk",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "uvicorn[standard]>=0.15.0",
        "pandas>=1.3.0",
        "numpy>=1.21.0",
        "scikit-learn>=1.0.0",
        "xgboost>=1.5.0",
        "joblib>=1.1.0",
        "mlflow>=1.20.0",
        "requests>=2.26.0",
        "streamlit>=1.0.0"
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.9",
            "mypy>=0.910",
        ]
    },
    entry_points={
        "console_scripts": [
            "student-prediction=main:main",
        ],
    },
)