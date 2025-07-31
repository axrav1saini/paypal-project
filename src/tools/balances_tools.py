import requests
import logging
import json
from collections import defaultdict
from typing import Dict, Any
from mlorchsdk import RaptorCallClient

def fetch_collectible_balance(account_number: str) -> dict:
    '''
    Calls PayPal API to fetch collectible balance using the secure RaptorCallClient.
    '''
    print(f"--- Tool: fetch_collectible_balance called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # 1. Define the API URL with query parameters embedded
        api_url = f"https://msmaster.qa.paypal.com:13879/v1/collections/balances?account_no={account_number}&product=PAYPAL_BALANCE&balance_types=COLLECTIBLE_BALANCE&balance_types=DELINQUENT_AMOUNT"

        print(f"Making API request to: {api_url}")

        # 2. Instantiate the RaptorCallClient
        # NOTE: Replace the service names with the actual names registered in Keymaker.
        # This is crucial for the client to fetch the correct security certificates.
        client = RaptorCallClient(
            url=api_url,
            method='get',
        )

        # 3. Send the request and return the response
        # The client handles certificate management and secure connection.
        print("Sending request...")
        response_data = client.send_request()
        print(f"API call successful. Response received.")
        return {
            "status": "success",
            "data": response_data
        }
        
    except Exception as e:
        # The client may raise exceptions, which we catch here
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        print(f"API call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        # Log the full exception for debugging
        logging.exception(f"fetch_collectible_balance failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }

def fetch_current_accounts(account_number: str) -> dict:
    '''
    Calls PayPal API to fetch detailed current account balances.
    '''
    print(f"--- Tool: fetch_current_accounts called for account: {account_number} ---")
    
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        api_url = "https://msmaster.qa.paypal.com:19041/v1/financial-account/current-accounts"
        
        security_context = {
            "global_session_id": "c295010b-b0aa-44f0-9d34-a664ab2ce2bd",
            "actor": {
                "account_number": account_number,
                "id": "1413362",
                "user_type": "ADMIN",
                "auth_claims": ["USERNAME", "PASSWORD"]
            },
            "subjects": [{
                "subject": {
                    "account_number": account_number,
                    "id": "1413362",
                    "auth_claims": ["USERNAME", "PASSWORD"],
                    "auth_state": "LOGGEDIN"
                }
            }]
        }
        
        client = RaptorCallClient(
            url=api_url,
            method='get',
            headers={
                'X-PayPal-Security-Context': json.dumps(security_context),
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        
        response_data = client.send_request()
        print(f"Current accounts API call successful")
        return {
            "status": "success",
            "data": response_data
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        logging.exception(f"fetch_current_accounts failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"API call failed: {e}",
            "error_details": error_details
        }

def group_balances_by_currency(collections_data, current_accounts_data):
    '''
    Groups balances by currency from both APIs and calculates net balances.
    '''
    currency_balances = defaultdict(lambda: {
        'collections_balance': 0.0,
        'current_account_balance': 0.0,
        'net_balance': 0.0
    })
    
    # Process collections API data
    if isinstance(collections_data, list):
        for balance_entry in collections_data:
            if isinstance(balance_entry, dict) and 'balances' in balance_entry:
                for balance in balance_entry['balances']:
                    if isinstance(balance, dict):
                        currency = balance.get('currency_code')
                        value = float(balance.get('value', 0))
                        if currency:
                            currency_balances[currency]['collections_balance'] += value
    
    # Process current accounts API data
    if isinstance(current_accounts_data, dict) and 'items' in current_accounts_data:
        for account in current_accounts_data['items']:
            if isinstance(account, dict):
                currency = account.get('currency_code')
                if currency:
                    # Use total_balance as the primary balance
                    total_balance = account.get('total_balance', {})
                    if isinstance(total_balance, dict):
                        value = float(total_balance.get('value', 0))
                        currency_balances[currency]['current_account_balance'] += value
    
    # Calculate net balances
    for currency in currency_balances:
        collections_bal = currency_balances[currency]['collections_balance']
        current_bal = currency_balances[currency]['current_account_balance']
        currency_balances[currency]['net_balance'] = collections_bal + current_bal
    
    return dict(currency_balances)

def get_comprehensive_balance_view(account_number: str) -> dict:
    '''
    Fetches data from both APIs and presents a comprehensive balance view grouped by currency.
    '''
    print(f"--- Tool: get_comprehensive_balance_view called for account: {account_number} ---")
    
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Fetch data from both APIs
        print("Fetching collections balance data...")
        collections_response = fetch_collectible_balance(account_number)
        
        print("Fetching current accounts data...")
        current_accounts_response = fetch_current_accounts(account_number)
        
        # Check for errors in API responses
        if collections_response.get('status') == 'error':
            return {
                "status": "error",
                "error_message": f"Collections API failed: {collections_response.get('error_message')}"
            }
        
        if current_accounts_response.get('status') == 'error':
            return {
                "status": "error",
                "error_message": f"Current accounts API failed: {current_accounts_response.get('error_message')}"
            }
        
        # Group balances by currency
        currency_grouped_balances = group_balances_by_currency(
            collections_response, 
            current_accounts_response
        )
        
        # Prepare comprehensive response
        result = {
            "status": "success",
            "account_number": account_number,
            "part_1_collections_api": {
                "raw_response": collections_response,
                "balances_by_currency": {}
            },
            "part_2_current_accounts_api": {
                "raw_response": current_accounts_response,
                "balances_by_currency": {}
            },
            "currency_summary": currency_grouped_balances
        }
        
        # Extract currency balances for part 1 (collections)
        if isinstance(collections_response, list):
            collections_currencies = defaultdict(float)
            for balance_entry in collections_response:
                if isinstance(balance_entry, dict) and 'balances' in balance_entry:
                    for balance in balance_entry['balances']:
                        if isinstance(balance, dict):
                            currency = balance.get('currency_code')
                            value = float(balance.get('value', 0))
                            if currency:
                                collections_currencies[currency] += value
            result["part_1_collections_api"]["balances_by_currency"] = dict(collections_currencies)
        
        # Extract currency balances for part 2 (current accounts)
        if isinstance(current_accounts_response, dict) and 'items' in current_accounts_response:
            current_currencies = defaultdict(float)
            for account in current_accounts_response['items']:
                if isinstance(account, dict):
                    currency = account.get('currency_code')
                    if currency:
                        total_balance = account.get('total_balance', {})
                        if isinstance(total_balance, dict):
                            value = float(total_balance.get('value', 0))
                            current_currencies[currency] += value
            result["part_2_current_accounts_api"]["balances_by_currency"] = dict(current_currencies)
        
        print("Comprehensive balance view generated successfully")
        return result
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        logging.exception(f"get_comprehensive_balance_view failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Failed to generate comprehensive balance view: {e}",
            "error_details": error_details
        }

def convert_currency(input_currency: str, input_amount: str, target_currency: str, account_number: str = "4791822411484502953", conversion_reason: str = "FX_ON_BALANCE_TRANSFER") -> dict:
    '''
    Converts currency amounts using PayPal's exchange rate API.
    
    Args:
        input_currency: Source currency code (e.g., "GBP", "USD", "EUR")
        input_amount: Amount to convert (e.g., "200", "150.50", "-100")
        target_currency: Target currency code (e.g., "USD", "EUR", "GBP")
        account_number: Account number for context (defaults to example account)
        conversion_reason: Conversion reason code (defaults to "FX_ON_BALANCE_TRANSFER")
                          Valid values:
                          - WITHDRAW: Currency conversion reason
                          - FX_ON_SENDER: For purchasing goods/services
                          - FX_ON_RECEIVER: For receiving funds
                          - FX_ON_EXISTING_RATE: Using previous rate
                          - FX_ON_BALANCE_TRANSFER: For balance transfer (default)
                          - NON_TRANSACTION_FX: For non-transaction purposes
                          - MARKET_RATE_FX: Customer rate without fee
    
    Returns:
        dict: API response with conversion details or error information
    '''
    print(f"--- Tool: convert_currency called ---")
    print(f"Converting {input_amount} {input_currency} to {target_currency} (reason: {conversion_reason})")
    
    # Basic input validation
    if not input_currency or not input_amount or not target_currency:
        return {
            "status": "error",
            "error_message": "All fields are required: input_currency, input_amount, target_currency"
        }
    
    # Validate conversion reason
    valid_reasons = [
        "WITHDRAW", "FX_ON_SENDER", "FX_ON_RECEIVER", "FX_ON_EXISTING_RATE", 
        "FX_ON_BALANCE_TRANSFER", "NON_TRANSACTION_FX", "MARKET_RATE_FX"
    ]
    if conversion_reason not in valid_reasons:
        return {
            "status": "error",
            "error_message": f"Invalid conversion_reason. Valid values: {', '.join(valid_reasons)}"
        }
    
    if input_currency == target_currency:
        return {
            "status": "success",
            "message": "Source and target currencies are the same",
            "converted_amount": {
                "currency_code": target_currency,
                "value": input_amount
            },
            "exchange_rate": "1.0"
        }
    
    try:
        # Determine trade_type based on amount sign
        amount_value = float(input_amount)
        trade_type = "BUY" if amount_value < 0 else "SELL"
        absolute_amount = str(abs(amount_value))
        
        print(f"Amount: {amount_value}, Trade Type: {trade_type}, Absolute Amount: {absolute_amount}")
        
        # API endpoint
        api_url = "https://msmaster.qa.paypal.com:14828/v2/pricing/exchange-currency"
        
        # Security context
        security_context = {
            "actor": {
                "account_number": "5078560537880629119",
                "auth_claims": ["CLIENT_ID", "CLIENT_SECRET"]
            },
            "scopes": ["https://uri.paypal.com/services/pricing/exchange-currency/read"],
            "subjects": [{
                "subject": {
                    "account_number": "5078560537880629119",
                    "auth_claims": ["CLIENT_ID", "CLIENT_SECRET"],
                    "auth_state": "LOGGEDIN"
                }
            }]
        }
        
        # Request payload
        payload = {
            "amount": {
                "currency_code": input_currency.upper(),
                "value": absolute_amount
            },
            "target_currency_code": target_currency.upper(),
            "direction": "BACKWARD",
            "user_profile": {
                "account_number": account_number,
                "account_type": "PERSONAL",
                "legal_country_code": "US"
            },
            "conversion_reason": conversion_reason,
            "conversion_rate_type": "CUSTOMER",
            "trade_type": trade_type
        }
        
        print(f"Making currency conversion API request...")
        
        # Use RaptorCallClient for secure API call
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers={
                'X-PAYPAL-SECURITY-CONTEXT': json.dumps(security_context),
                'Authorization': 'Bearer access_token6V7rbVwmlM1gFZKW_8QtzWXqpcwQ6T5vhEGYNJDAAdn3paCgRpdeMdVYmWzgbKSsECednupJ3Zx5Xd-g',
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            },
            body=payload
        )
        
        response_data = client.send_request()
        print(f"Currency conversion API call successful")
        
        return {
            "status": "success",
            "input_amount": f"{input_amount} {input_currency}",
            "target_currency": target_currency,
            "conversion_reason": conversion_reason,
            "trade_type": trade_type,
            "conversion_data": response_data
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        print(f"Currency conversion API call failed: {type(e).__name__}")
        logging.exception(f"convert_currency failed for {input_amount} {input_currency} to {target_currency}")
        
        return {
            "status": "error",
            "error_message": f"Currency conversion failed: {e}",
            "error_details": error_details,
            "input_amount": f"{input_amount} {input_currency}",
            "target_currency": target_currency
        }