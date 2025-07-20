import logging
import json
from mlorchsdk import RaptorCallClient

def get_account_limitations(account_number: str) -> dict:
    '''
    Calls PayPal API to fetch current limitations for an account using the secure RaptorCallClient.
    Returns the complete API response for the LLM to process and format as needed.
    '''
    print(f"--- Tool: get_account_limitations called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Define the API URL for limitations
        api_url = f"https://msmaster.qa.paypal.com:20541/v2/risk/limitations?account_number={account_number}"

        print(f"Making API request to: {api_url}")
        print(f"Account number in request: {account_number}")

        # Instantiate the RaptorCallClient
        client = RaptorCallClient(
            url=api_url,
            method='get'
        )

        # Send the request and return the response
        print("Sending request...")
        response_data = client.send_request()
        print(f"API call successful. Response received.")
        
        # Return the complete response for LLM processing
        return response_data
        
    except Exception as e:
        # The client may raise exceptions, which we catch here
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "api_url": api_url,
            "account_number": account_number
        }
        
        print(f"API call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        # Log the full exception for debugging
        logging.exception(f"get_account_limitations failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }

def add_account_limitation(account_number: str, request_body: str) -> dict:
    '''
    Adds a limitation to an account. User provides the complete JSON request body.
    Workflow: User should first call get_account_limitations, then call this function.
    '''
    print(f"--- Tool: add_account_limitation called for account: {account_number} ---")
    print(f"Request body: {request_body}")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    if not request_body or not request_body.strip():
        return {
            "status": "error",
            "error_message": "Request body JSON is required and cannot be empty."
        }
    
    try:
        # Validate that request_body is valid JSON
        json.loads(request_body)
    except json.JSONDecodeError as e:
        return {
            "status": "error",
            "error_message": f"Invalid JSON in request body: {e}"
        }
    
    try:
        # Define the API URL for adding limitations
        api_url = "https://te-lock-to-limitation.qa.paypal.com:20541/v2/risk/limitations"
        
        # Prepare headers matching the cURL format
        headers = {
            'X-PAYPAL-SECURITY-CONTEXT': f'{{"actor": {{"id": "123", "user_type": "ADMIN"}}, "subjects": [{{"subject": {{"account_number": "{account_number}"}}}}]}}',
            'Content-Type': 'application/json'
        }

        print(f"Making API request to: {api_url}")
        print(f"Request body: {request_body}")

        # Instantiate the RaptorCallClient for POST request
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=json.loads(request_body)
        )

        # Send the request
        print("Sending add limitation request...")
        response_data = client.send_request()
        print(f"Add limitation API call successful.")
        
        return response_data
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "api_url": api_url,
            "account_number": account_number,
            "request_body": request_body
        }
        
        print(f"Add limitation API call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"add_account_limitation failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Failed to add limitation: {e}",
            "error_details": error_details
        }

def delete_account_limitation(account_number: str, limitation_id: str, memo: str = "") -> dict:

    '''
    THIS FEATURE DOES NOT WORK CURRENTLY AS DELETE , PATCH IS NOT SUPPORTED BY ML_ORCH_SDK LIBRARY
    SUPPORT REQUEST HAS BEEN RAISED AND THIS FEATURE WILL GO LIVE WHEN ITS SUPPORTED
    REFERANCE SLACK THREAD : https://paypal.slack.com/archives/C03D2NAA83C/p1752223926909339
    '''
    '''
    Deletes a specific limitation from an account with memo explaining the reason.
    '''
    print(f"--- Tool: delete_account_limitation called for account: {account_number} ---")
    print(f"Deleting limitation ID: {limitation_id}")
    print(f"Memo: {memo}")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    if not limitation_id or not limitation_id.strip():
        return {
            "status": "error",
            "error_message": "Limitation ID is required and cannot be empty."
        }
    
    try:
        # Define the API URL for deleting limitations
        api_url = f"https://msmaster.qa.paypal.com:20541/v2/risk/limitations/{limitation_id}"
        
        # Prepare headers matching the cURL format
        headers = {
            'CORRELATION-ID': 'b1d1f06c7246c',
            'X-PAYPAL-SECURITY-CONTEXT': f'{{"actor": {{"id": "123", "user_type": "ADMIN"}}, "subjects": [{{"subject": {{"account_number": "{account_number}"}}}}]}}',
            'Content-Type': 'application/json'
        }
        
        # Prepare the payload with memo
        payload = {
            "memo": memo if memo else "Lifting Limitation as part of case review"
        }

        print(f"Making API request to: {api_url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")

        # Instantiate the RaptorCallClient for DELETE request
        client = RaptorCallClient(
            url=api_url,
            method='delete',
            headers=headers,
            body=payload
        )

        # Send the request
        print("Sending delete limitation request...")
        response_data = client.send_request()
        print(f"Delete limitation API call successful.")
        
        return response_data
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "api_url": api_url,
            "account_number": account_number,
            "limitation_id": limitation_id,
            "memo": memo
        }
        
        print(f"Delete limitation API call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"delete_account_limitation failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Failed to delete limitation: {e}",
            "error_details": error_details
        }