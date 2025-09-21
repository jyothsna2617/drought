import json
import pytest

# Import your Lambda handler
from penny.lambda_function import lambda_handler

def test_lambda_handler_basic():
    """Test if Lambda handler runs without crashing"""
    event = {}   # you can simulate input event
    context = {} # mock context
    response = lambda_handler(event, context)

    # Ensure response is a dict or str (adjust based on your function)
    assert response is not None
    assert isinstance(response, (dict, str))

def test_lambda_handler_with_sample_event():
    """Test with a sample API Gateway-like event"""
    event = {
        "body": json.dumps({"message": "hello"})
    }
    context = {}
    response = lambda_handler(event, context)

    # Example check if response has statusCode (if using API Gateway style)
    if isinstance(response, dict) and "statusCode" in response:
        assert response["statusCode"] in [200, 400, 500]
