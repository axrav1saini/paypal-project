import logging
import json
from typing import Union
from mlorchsdk import RaptorCallClient

def get_all_account_limitations(account_number: str) -> Union[dict, list, str]:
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
        
        logging.exception(f"get_account_limitations failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }

def get_active_account_limitations(account_number: str) -> Union[dict, list, str]:
    '''
    Fetches only ACTIVE limitations for an account. Use this function when:
    - User wants to delete limitations (to show only active ones)
    - User specifically asks for active limitations only
    
    Use get_all_account_limitations() when user wants to see ALL limitations regardless of status.
    '''
    print(f"--- Tool: get_active_account_limitations called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Define the API URL for active limitations only
        api_url = f"https://msmaster.qa.paypal.com:20541/v2/risk/limitations?account_number={account_number}&status=ACTIVE"

        print(f"Making API request to: {api_url}")
        print(f"Account number in request: {account_number}")

        # Instantiate the RaptorCallClient
        client = RaptorCallClient(
            url=api_url,
            method='get'
        )

        # Send the request and return the response
        print("Sending request for active limitations...")
        response_data = client.send_request()
        print(f"API call successful. Active limitations response received.")
        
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
        
        logging.exception(f"get_active_account_limitations failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }

def generate_limitation_body(type_id: str, level: str = "") -> dict:
    '''
    Generates the request body for adding limitations to an account.
    
    Args:
        type_id (str): The limitation type ID (required)
        level (str, optional): The limitation level as string (optional)
    
    Returns:
        dict: The request body for the limitation API
        
    Examples:
        generate_limitation_body("250") -> {"type_id": "250"}
        generate_limitation_body("250", "1") -> {"type_id": "250", "level": 1}
    '''
    print(f"--- Tool: generate_limitation_body called with type_id: {type_id}, level: {level} ---")
    
    # Basic input validation
    if not type_id or not type_id.strip():
        return {
            "status": "error",
            "error_message": "type_id is required and cannot be empty."
        }
    
    try:
        # Start with basic body containing type_id
        body = {"type_id": type_id.strip()}
        
        # Add level if provided
        if level and level.strip():
            body["level"] = level.strip()
            print(f"Generated body with level: {body}")
        else:
            print(f"Generated body without level: {body}")
        
        return {
            "status": "success",
            "body": body,
            "json_string": json.dumps(body)
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "type_id": type_id,
            "level": level
        }
        
        print(f"generate_limitation_body failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"generate_limitation_body failed")
        
        return {
            "status": "error",
            "error_message": f"Failed to generate limitation body: {e}",
            "error_details": error_details
        }
    
def add_account_limitation(account_number: str, type_id: str, level: str = "") -> Union[dict, list, str]:
    '''
    Adds a limitation to an account using type_id and optional level.
    This function generates the request body and sends the API request.
    
    Args:
        account_number (str): The account number to add limitation to
        type_id (str): The limitation type ID (required)
        level (str, optional): The limitation level (optional)
    
    Returns:
        dict: API response or error details
        
    IMPORTANT: When this function succeeds, the response contains a "links" array with the new limitation ID.
    Extract the limitation ID from the href URL (e.g., "1116708889" from ".../limitations/1116708889") 
    and clearly present it to the user as "New limitation ID: [ID]".
    '''
    print(f"--- Tool: add_account_limitation called for account: {account_number} ---")
    print(f"Type ID: {type_id}, Level: {level}")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    # Generate the request body using generate_limitation_body
    body_result = generate_limitation_body(type_id, level)
    
    if body_result.get("status") == "error":
        return body_result
    
    request_body = body_result["body"]
    
    try:
        # Define the API URL for adding limitations
        api_url = "https://te-lock-to-limitation.qa.paypal.com:20541/v2/risk/limitations"
        
        # Prepare headers matching the cURL format
        headers = {
            'X-PAYPAL-SECURITY-CONTEXT': f'{{"actor": {{"id": "123", "user_type": "ADMIN"}}, "subjects": [{{"subject": {{"account_number": "{account_number}"}}}}]}}',
            'Content-Type': 'application/json'
        }

        print(f"Making API request to: {api_url}")
        print(f"Request body: {json.dumps(request_body, indent=2)}")

        # Instantiate the RaptorCallClient for POST request
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=request_body
        )

        # Send the request
        print("Sending add limitation request...")
        response_data = client.send_request()
        print(f"Add limitation API call successful.")
        
        return {
            "status": "success",
            "data": response_data,
            "account_number": account_number,
            "type_id": type_id,
            "level": level,
            "operation": "add_limitation"
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "api_url": api_url,
            "account_number": account_number,
            "type_id": type_id,
            "level": level,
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

def delete_account_limitation(account_number: str, limitation_id: str, memo: str = "") -> Union[dict, list, str]:

    '''
    THIS FEATURE WILL BE SUPPORTED WHEN MY PROPOSED CHANGES WILL BE IMPLEMENTED
    IN THE SDK ITSELF. CURRENTLY WORKS WITH A LOCAL MODIFICATION TO THE SDK
    
    REFERENCE SLACK THREAD : https://paypal.slack.com/archives/C03D2NAA83C/p1752223926909339
    '''

    '''
    Deletes a specific limitation from an account with memo explaining the reason.
    '''
    print(f"--- Tool: delete_account_limitation called for account: {account_number} ---")
    print(f"Deleting limitation ID: {limitation_id}")
    print(f"Memo: {memo}")
    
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
        
        headers = {
            'CORRELATION-ID': 'b1d1f06c7246c',
            'X-PAYPAL-SECURITY-CONTEXT': f'{{"actor": {{"id": "123", "user_type": "ADMIN"}}, "subjects": [{{"subject": {{"account_number": "{account_number}"}}}}]}}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "memo": memo if memo else "Lifting Limitation as part of case review"
        }

        print(f"Making API request to: {api_url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")

        client = RaptorCallClient(
            url=api_url,
            method='delete',
            headers=headers,
            body=payload
        )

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