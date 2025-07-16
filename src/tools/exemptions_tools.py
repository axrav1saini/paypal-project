import requests
import logging
import json
from mlorchsdk import RaptorCallClient
  
def fetch_exemptions_service(account_number: str) -> dict:
    '''
    Calls PayPal API to fetch exemptions using the secure RaptorCallClient.
    '''
    print(f"--- Tool: fetch_exemptions_service called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # 1. Define the parameters for the RaptorCallClient
        api_url = "https://msmaster.qa.paypal.com:32526/v1/collections/exemptions"
        
        # 2. Prepare headers with complete security context
        headers = {
            "X-PayPal-Security-Context": f'{{"global_session_id":"c295010b-b0aa-44f0-9d34-a664ab2ce2bd", "actor": {{"account_number": "{account_number}","id": "1413362","user_type":"ADMIN","auth_claims": [ "USERNAME","PASSWORD"]}},"subjects": [{{"subject": {{"account_number": "{account_number}","id": "1413362","auth_claims": ["USERNAME","PASSWORD"], "auth_state": "LOGGEDIN"}}}}]}}',
            "Content-Type": "application/json"
        }

        print(f"Making API request to: {api_url}")
        print(f"Headers (sanitized): Content-Type: {headers['Content-Type']}, X-PayPal-Security-Context: [REDACTED]")
        print(f"Account number in request: {account_number}")

        # 3. Instantiate the RaptorCallClient
        # NOTE: Replace the service names with the actual names registered in Keymaker.
        # This is crucial for the client to fetch the correct security certificates.
        client = RaptorCallClient(
            url=api_url,
            method='get',
            headers=headers,
        )

        # 4. Send the request and return the response
        # The client handles certificate management and secure connection.
        print("Sending request...")
        response_data = client.send_request()
        print(f"API call successful. Response received.")
        return response_data
        
    except Exception as e:
        # The client may raise exceptions, which we catch here
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "api_url": api_url,
            "account_number": account_number,
            "headers_present": list(headers.keys()) if 'headers' in locals() else None
        }
        
        print(f"API call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        # Log the full exception for debugging
        logging.exception(f"fetch_exemptions_service failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }