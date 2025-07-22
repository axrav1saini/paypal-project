import requests
import logging
import json
from typing import Dict, Any
from mlorchsdk import RaptorCallClient
from .balances_tools import get_comprehensive_balance_view

def remove_chargeoff_tags(account_number: str) -> dict:
    '''
    THIS FEATURE DOES NOT WORK CURRENTLY AS DELETE , PATCH IS NOT SUPPORTED BY ML_ORCH_SDK LIBRARY
    SUPPORT REQUEST HAS BEEN RAISED AND THIS FEATURE WILL GO LIVE WHEN ITS SUPPORTED
    REFERANCE SLACK THREAD : https://paypal.slack.com/archives/C03D2NAA83C/p1752223926909339
    '''
    '''
    Removes chargeoff tags from a PayPal account using PATCH method.
    '''
    print(f"--- Tool: remove_chargeoff_tags called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Define the API URL - replace with actual endpoint from your curl
        api_url = "https://msmaster.qa.paypal.com:22907/v2/customer/accounts/{account_number}"  

        print(f"Making remove chargeoff tags PATCH request to: {api_url}")

        # Build security context with user-provided account number
        security_context = {
            "actor": {
                "id": "227254",
                "auth_claims": ["CLIENT_ID_SECRET"],
                "auth_state": "LOGGEDIN",
                "account_number": account_number,
                "party_id": account_number,
                "user_type": "API_CALLER"
            },
            "scopes": [],
            "subjects": [{
                "subject": {
                    "id": "227254",
                    "auth_claims": ["REFRESH_TOKEN"],
                    "auth_state": "REMEMBERED",
                    "account_number": account_number,
                    "party_id": account_number,
                    "user_type": "CONSUMER"
                },
                "features": []
            }]
        }

        # Instantiate the RaptorCallClient for PATCH request
        client = RaptorCallClient(
            url=api_url,
            method='patch',
            headers={
                'CORRELATION-ID': 'b1d1f06c7246c',
                'Content-Type': 'application/json-patch+json',
                'X-PAYPAL-SECURITY-CONTEXT': json.dumps(security_context),
                'CLIENT_INFO': 'ppaasportal',
                'Accept': 'application/json'
            }
        )

        # Send the PATCH request to remove chargeoff tags
        print("Sending remove chargeoff tags PATCH request...")
        response_data = client.send_request()
        print(f"Remove chargeoff tags PATCH call successful. Response received.")
        
        return {
            "status": "success",
            "data": response_data,
            "account_number": account_number,
            "operation": "remove_chargeoff_tags"
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        print(f"Remove chargeoff tags PATCH call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"remove_chargeoff_tags failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Remove chargeoff tags PATCH call failed: {e}",
            "error_details": error_details,
            "account_number": account_number,
            "operation": "remove_chargeoff_tags"
        }

def analyze_chargeoff_eligibility(account_number: str) -> dict:
    '''
    Analyzes why an account wasn't charged off by examining collectible vs current balances.
    '''
    print(f"--- Tool: analyze_chargeoff_eligibility called for account: {account_number} ---")
    
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Get comprehensive balance view
        balance_data = get_comprehensive_balance_view(account_number)
        
        if balance_data.get('status') == 'error':
            return {
                "status": "error",
                "error_message": f"Failed to fetch balance data: {balance_data.get('error_message')}",
                "account_number": account_number
            }
        
        return {
            "status": "success",
            "account_number": account_number,
            "operation": "chargeoff_eligibility_analysis",
            "balance_analysis": balance_data
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        logging.exception(f"analyze_chargeoff_eligibility failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Chargeoff analysis failed: {e}",
            "error_details": error_details,
            "account_number": account_number,
            "operation": "chargeoff_eligibility_analysis"
        }