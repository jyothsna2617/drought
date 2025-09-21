import json
import os
import pickle
import numpy as np
import boto3

# Initialize S3 client
s3_client = boto3.client('s3')

# Define global variables for the model and bucket name
# These are now hardcoded based on your input to simplify deployment.
MODEL_FILE_PATH = '/tmp/drought_model.pkl'
S3_BUCKET_NAME = 'yelloyello'
S3_MODEL_KEY = 'drought_model.pkl'
model = None

def load_model_from_s3():
    """
    Downloads the model file from S3 to the /tmp directory and loads it.
    This is designed to run once per Lambda container lifecycle.
    """
    global model
    if model is None:
        if S3_BUCKET_NAME and S3_MODEL_KEY:
            try:
                # Download the model file from S3
                s3_client.download_file(S3_BUCKET_NAME, S3_MODEL_KEY, MODEL_FILE_PATH)
                
                # Load the model using pickle
                with open(MODEL_FILE_PATH, 'rb') as f:
                    model = pickle.load(f)
                print("Model loaded successfully from S3.")
            except Exception as e:
                print(f"Error loading model from S3: {e}")
                raise RuntimeError(f"Could not load model from S3: {e}")
        else:
            raise RuntimeError("S3_BUCKET_NAME or S3_MODEL_KEY environment variables are not set.")
    return model

def lambda_handler(event, context):
    """
    This is the main function that AWS Lambda will execute.
    It handles the API Gateway event and returns a response.
    """
    
    # Check if the model is loaded, if not, load it.
    try:
        loaded_model = load_model_from_s3()
    except RuntimeError as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
        
    # Process the request body
    try:
        # The body is a JSON string from API Gateway, so we need to parse it
        data = json.loads(event['body'])
        
        # Prepare features in the correct order as expected by the model
        features = np.array([[
            data['precipitation'],
            data['temperature'],
            data['temp_max'],
            data['temp_min'],
            data['humidity'],
            data['pressure'],
            data['wind_speed']
        ]])
    except (json.JSONDecodeError, KeyError) as e:
        # Handle malformed JSON or missing keys
        return {
            'statusCode': 400,
            'body': json.dumps({'error': f"Invalid input format or missing parameter: {e}"})
        }

    # Make prediction
    try:
        prediction = loaded_model.predict(features)[0]
        probabilities = loaded_model.predict_proba(features)[0]
        
        # Map prediction result to human-readable severity
        severity_map = {
            0: "No Drought",
            1: "Mild Drought",
            2: "Moderate Drought",
            3: "Severe Drought",
            4: "Extreme Drought"
        }
        
        # Build the response body
        response_body = {
            "drought_category": int(prediction),
            "severity": severity_map.get(prediction, "Unknown"),
            "confidence": float(max(probabilities)),
            "model_accuracy": 0.558
        }
        
        return {
            'statusCode': 200,
            'body': json.dumps(response_body)
        }
    except Exception as e:
        # Handle any other unexpected errors during prediction
        print(f"Prediction error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'An unexpected error occurred during prediction.'})
        }
