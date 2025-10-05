import boto3
import zipfile
import os
import sys
from io import BytesIO

def create_deployment_package():
    """Create a deployment package for AWS Lambda"""
    print("Creating deployment package...")
    
    # Create a zip file
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # Add the lambda function
        zip_file.write('lambda_function.py', 'lambda_function.py')
        
        # Add the requirements
        requirements = """
pandas==2.0.3
numpy==1.22.4
scikit-learn==1.3.0
xgboost==2.0.3
boto3==1.34.159
"""
        
        zip_file.writestr('requirements.txt', requirements)
    
    # Save the zip file
    zip_buffer.seek(0)
    with open('deployment_package.zip', 'wb') as f:
        f.write(zip_buffer.read())
    
    print("Deployment package created: deployment_package.zip")

def deploy_to_lambda():
    """Deploy the function to AWS Lambda"""
    print("Deploying to AWS Lambda...")
    
    # Initialize boto3 client
    lambda_client = boto3.client('lambda', region_name='us-east-1')  # Change region as needed
    
    # Read the deployment package
    with open('deployment_package.zip', 'rb') as f:
        zip_content = f.read()
    
    function_name = 'student-dropout-prediction'
    
    try:
        # Update the existing function
        response = lambda_client.update_function_code(
            FunctionName=function_name,
            ZipFile=zip_content
        )
        print(f"Function {function_name} updated successfully!")
        print(f"Function ARN: {response['FunctionArn']}")
        
    except lambda_client.exceptions.ResourceNotFoundException:
        # Create a new function if it doesn't exist
        iam_client = boto3.client('iam')
        
        # Get the default execution role (you may need to adjust this)
        role_arn = 'arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role'  # Replace with your role ARN
        
        response = lambda_client.create_function(
            FunctionName=function_name,
            Runtime='python3.11',
            Role=role_arn,
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zip_content},
            Description='Student Dropout Risk Prediction API',
            Timeout=30,
            MemorySize=1024,
            Environment={
                'Variables': {
                    'MODEL_BUCKET_NAME': 'student-dropout-models'
                }
            }
        )
        print(f"Function {function_name} created successfully!")
        print(f"Function ARN: {response['FunctionArn']}")
    
    # Also create an API Gateway trigger if needed
    print("Deployment completed!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python deploy_lambda.py [package|deploy]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "package":
        create_deployment_package()
    elif command == "deploy":
        create_deployment_package()
        deploy_to_lambda()
    else:
        print("Invalid command. Use 'package' or 'deploy'.")