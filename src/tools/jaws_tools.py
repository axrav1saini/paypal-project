import requests
import logging
import json
from typing import Dict, Any, List
from mlorchsdk import RaptorCallClient

def parse_funds_input(funds_input: str) -> List[Dict[str, str]]:
    '''
    Parses user input for multiple currencies and amounts.
    
    Args:
        funds_input: String with currency:amount pairs (e.g., "USD:100,INR:-666666" or "USD:100")
    
    Returns:
        List of dictionaries with currency and fundsInCents
    '''
    funds_list = []
    
    try:
        # Split by comma for multiple currencies
        currency_pairs = funds_input.split(',')
        
        for pair in currency_pairs:
            if ':' in pair:
                currency, amount = pair.strip().split(':', 1)
                funds_list.append({
                    "currency": currency.strip().upper(),
                    "fundsInCents": str(int(amount.strip()))
                })
            else:
                # If no colon, treat as single amount for primary currency
                # This will be handled in the calling function
                pass
                
    except (ValueError, IndexError) as e:
        logging.warning(f"Error parsing funds input: {funds_input}, error: {e}")
    
    return funds_list

def generate_account_creation_body(primary_currency: str, country_code: str, funds_input: str) -> Dict[str, Any]:
    '''
    Generates request body for account creation with multiple currency support.
    
    Args:
        primary_currency: Primary currency for the account
        country_code: Country code for the account
        funds_input: String with currency:amount pairs or single amount
    
    Returns:
        Dictionary containing the request body
    '''
    # Parse funds input
    if ':' in funds_input:
        # Multiple currencies specified
        funds_list = parse_funds_input(funds_input)
    else:
        # Single amount for primary currency
        funds_list = [{
            "currency": primary_currency.upper(),
            "fundsInCents": str(int(funds_input))
        }]
    
    return {
        "currency": primary_currency.upper(),
        "fund": funds_list,
        "country": country_code.upper(),
        "accountType": "PERSONAL"
    }

def generate_add_funds_body(funds_input: str) -> Dict[str, Any]:
    '''
    Generates request body for adding funds with multiple currency support.
    
    Args:
        funds_input: String with currency:amount pairs (e.g., "USD:-200,INR:-400" or "GBP:-800")
    
    Returns:
        Dictionary containing the request body
    '''
    # Must always specify currency:amount format
    if ':' not in funds_input:
        raise ValueError("Funds input must specify currency:amount format (e.g., 'USD:100' or 'USD:-200,INR:-400')")
    
    # Parse funds input
    funds_list = parse_funds_input(funds_input)
    
    if not funds_list:
        raise ValueError("No valid currency:amount pairs found in input")
    
    # Add success messages (keep fundsInCents as string - API accepts it)
    for fund in funds_list:
        fund["message"] = f"{fund['currency']} Fund added successfully"
    
    return {"fund": funds_list}

def create_test_account(primary_currency: str, country_code: str, initial_funds: str) -> dict:
    '''
    Creates a new test account with specified primary currency, country, and initial funds.
    
    Args:
        primary_currency: Primary currency for the account (e.g., "USD", "GBP", "EUR")
        country_code: Country code for the account (e.g., "US", "GB", "DE")
        initial_funds: Initial funds in cents - supports multiple currencies
                      Single: "100" (100 cents in primary currency)
                      Multiple: "USD:100,INR:-666666" (100 USD cents, -666666 INR cents)
    
    Returns:
        dict: API response with account creation details or error information
    '''
    print(f"--- Tool: create_test_account called ---")
    print(f"Creating test account: {primary_currency}, {country_code}, funds: {initial_funds}")
    
    # Basic input validation
    if not primary_currency or not country_code or not initial_funds:
        return {
            "status": "error",
            "error_message": "All fields are required: primary_currency, country_code, initial_funds"
        }
    
    try:
        # Generate request body using helper function
        payload = generate_account_creation_body(primary_currency, country_code, initial_funds)
        
        # API endpoint
        api_url = "http://jaws.paypalcorp.com:80/v1/QIJawsServices/restservices/user"
        
        print(f"Making JAWS test account creation API request...")
        
        # Use RaptorCallClient for secure API call
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers={
                'hostName': 'msmaster.qa.paypal.com',
                'Content-Type': 'application/json'
            },
            body=payload
        )
        
        response_data = client.send_request()
        print(f"JAWS test account creation API call successful")
        
        # Extract account number from response
        if isinstance(response_data, dict):
            account_number = response_data.get('accountNumber', 'Not found')
            account_type = response_data.get('accountType', 'personal')
        else:
            account_number = 'Not found'
            account_type = 'personal'
        
        return {
            "status": "success",
            "account_number": account_number,
            "account_details": {
                "primary_currency": primary_currency,
                "country": country_code,
                "initial_funds": initial_funds,
                "account_type": account_type,
                "funds_added": payload.get('fund', [])
            },
            "full_response": response_data
        }
        
    except ValueError as ve:
        return {
            "status": "error",
            "error_message": f"Invalid funds format: {ve}. Use single amount or 'CURRENCY:amount,CURRENCY:amount'"
        }
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        logging.exception(f"create_test_account failed for {primary_currency}/{country_code}")
        
        return {
            "status": "error",
            "error_message": f"Test account creation failed: {e}",
            "error_details": error_details
        }

def add_funds_to_account(account_number: str, funds_input: str) -> dict:
    '''
    Adds funds to an existing account - supports multiple currencies.
    
    Args:
        account_number: Target account number to add funds to
        funds_input: Funds in cents with currency specification required
                    Single: "USD:100" (100 USD cents)
                    Multiple: "USD:-200,INR:-400" (-200 USD cents, -400 INR cents)
    
    Returns:
        dict: API response with fund addition details or error information
    '''
    print(f"--- Tool: add_funds_to_account called ---")
    print(f"Adding funds to account {account_number}: {funds_input}")
    
    # Basic input validation
    if not account_number or not funds_input:
        return {
            "status": "error",
            "error_message": "Account number and funds_input are required"
        }
    
    if not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number cannot be empty"
        }
    
    try:
        # Generate request body using helper function
        payload = generate_add_funds_body(funds_input)
        
        # API endpoint
        api_url = f"http://jaws.paypalcorp.com:80/v1/QIJawsServices/restservices/user/{account_number}/funds"
        
        print(f"Making JAWS add funds API request for account {account_number}...")
        
        # Use RaptorCallClient for secure API call
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers={
                'hostName': 'te-ppnb-collections-lta.qa.paypal.com',
                'Content-Type': 'application/json'
            },
            body=payload
        )
        
        response_data = client.send_request()
        print(f"JAWS add funds API call successful")
        
        return {
            "status": "success",
            "account_number": account_number,
            "funds_processed": payload.get('fund', []),
            "summary": f"Successfully processed {len(payload.get('fund', []))} fund operations",
            "api_response": response_data
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        logging.exception(f"add_funds_to_account failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Fund addition failed: {e}",
            "error_details": error_details
        }