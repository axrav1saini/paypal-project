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

# Static mapping based on CollectionExemption Java enum
COLLECTION_EXEMPTIONS = {
    "CEASE AND DESIST": {
        "id": "1",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "CEASE_DESIST"
    },
    "BANKRUPTCY": {
        "id": "2", 
        "level": "account_level",
        "applicable_entity_type": "DEBTOR_TENANT_ACCOUNT",
        "enum_name": "BANKRUPTCY"
    },
    "ATTORNEY RETAINED": {
        "id": "3",
        "level": "product_level", 
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ATTORNEY_RETAINED"
    },
    "DECEASED": {
        "id": "4",
        "level": "account_level",
        "applicable_entity_type": "DEBTOR_TENANT_ACCOUNT",
        "enum_name": "DECEASED"
    },
    "UNDERAGE ACCOUNT": {
        "id": "5",
        "level": "account_level",
        "applicable_entity_type": "DEBTOR_TENANT_ACCOUNT",
        "enum_name": "EXEMPT_UNDERAGE_ACCOUNT"
    },
    "EXECUTIVE ESCALATION": {
        "id": "6",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "EXECUTIVE_ESCALATION"
    },
    "ESCALATED TO BETTER BUSINESS BUREAU (BBB)": {
        "id": "7",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ESCALATED_TO_BBB"
    },
    "FINANCIAL OMBUDSMAN SERVICE (FOS)": {
        "id": "8",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ESCALATED_TO_FOS"
    },
    "DISPUTE CLAIM": {
        "id": "9",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "DISPUTE_CLAIM"
    },
    "INT - MANAGED ACCOUNTS": {
        "id": "10",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "EXEMPT_MANAGED_ACCOUNT"
    },
    "DORMANT ACCOUNTS": {
        "id": "11",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "EXEMPT_DORMANT_ACCOUNT"
    },
    "SETTLED ACCOUNTS": {
        "id": "12",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "EXEMPT_SETTLED_ACCOUNT"
    },
    "ID THEFT": {
        "id": "14",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ID_THEFT"
    },
    "SPOOF/UNAUTHORIZED CLAIM": {
        "id": "15",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "SPOOF_UNAUTHORIZED_CLAIM"
    },
    "PAYMENT PLAN": {
        "id": "17",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "PAYMENT_PLAN"
    },
    "PAYPAL MISCELLANEOUS EXEMPTIONS": {
        "id": "18",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "PAYPAL_MISCELLANEOUS_EXEMPTIONS"
    },
    "PROOF OF DEBT": {
        "id": "19",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "PROOF_OF_DEBT_REQUESTED"
    },
    "DEBT SOLD": {
        "id": "20",
        "level": "account_level",
        "applicable_entity_type": "DEBTOR_TENANT_ACCOUNT",
        "enum_name": "DEBT_SOLD"
    },
    "GCP TEMP HOLD": {
        "id": "21",
        "level": "delinquency_level",
        "applicable_entity_type": "DELINQUENCY",
        "enum_name": "GCP_TEMP_HOLD"
    },
    "FRAUD-EXEMPT": {
        "id": "22",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "FRAUD_EXEMPT"
    },
    "ASSIGNED TO DEBT MANAGEMENT COMPANY (DMC)": {
        "id": "23",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ASSIGNED_TO_DMC"
    },
    # Common aliases
    "ASSIGNED_TO_DMC": {
        "id": "23",
        "level": "product_level",
        "applicable_entity_type": "PRODUCT",
        "enum_name": "ASSIGNED_TO_DMC"
    }
}

def get_exemption_info(exemption_name: str) -> dict:
    '''
    Looks up exemption information based on name and returns level and requirements.
    '''
    print(f"--- Tool: get_exemption_info called for: {exemption_name} ---")
    
    if not exemption_name:
        return {
            "status": "error",
            "error_message": "Exemption name is required"
        }
    
    exemption_name_upper = exemption_name.upper().strip()

    # Direct lookup
    exemption_info = COLLECTION_EXEMPTIONS.get(exemption_name_upper)
    
    if not exemption_info:
        for key, info in COLLECTION_EXEMPTIONS.items():
            if exemption_name_upper in key or key in exemption_name_upper:
                exemption_info = info
                exemption_name_upper = key
                break
    
    if not exemption_info:
        available_exemptions = list(COLLECTION_EXEMPTIONS.keys())
        return {
            "status": "error", 
            "error_message": f"Unknown exemption type: {exemption_name}",
            "available_exemptions": available_exemptions
        }
    
    # Define requirements based on level
    level = exemption_info["level"]
    requirements = {
        "account_level": ["exemption_name", "claim_verification_state", "account_number"],
        "product_level": ["exemption_name", "claim_verification_state", "account_number", "product_name"],
        "delinquency_level": ["exemption_name", "claim_verification_state", "account_number", "product_name", "delinquency_id"]
    }
    
    return {
        "status": "success",
        "exemption_name": exemption_name_upper,
        "exemption_id": exemption_info["id"],
        "exemption_level": level,
        "applicable_entity_type": exemption_info["applicable_entity_type"],
        "enum_name": exemption_info["enum_name"],
        "required_fields": requirements[level],
        "message": f"Found {level} exemption: {exemption_name_upper}"
    }

def generate_account_level_exemption_body(exemption_name: str, claim_verification_state: str, account_number: str) -> dict:
    '''
    Generates request body for account level exemption.
    '''
    print(f"--- Tool: generate_account_level_exemption_body called ---")
    
    if not exemption_name or not claim_verification_state or not account_number:
        return {
            "status": "error",
            "error_message": "All fields are required: exemption_name, claim_verification_state, account_number"
        }
    
    if claim_verification_state not in ["PENDING", "CONFIRMED"]:
        return {
            "status": "error",
            "error_message": "claim_verification_state must be either 'PENDING' or 'CONFIRMED'"
        }
    
    # Verify this is actually an account level exemption
    exemption_info = get_exemption_info(exemption_name)
    if exemption_info.get("status") == "error":
        return exemption_info
    
    if exemption_info.get("exemption_level") != "account_level":
        return {
            "status": "error",
            "error_message": f"{exemption_name} is a {exemption_info.get('exemption_level')} exemption, not account level"
        }
    
    request_body = {
        "type": {
            "name": exemption_info.get("enum_name"),
            "applicable_entity_type": exemption_info.get("applicable_entity_type")
        },
        "claim_verification_state": claim_verification_state,
        "teammate_created": "collections-chatbot",
        "applied_to_entity": {
            "delinquency_id": "-1",
            "product_name": "STANDARD_BALANCE_ACCOUNT",
            "tenant_name": "PAYPAL",
            "debt_id": account_number,
            "account_number": account_number
        }
    }
    
    return {
        "status": "success",
        "exemption_type": "account_level",
        "exemption_id": exemption_info.get("exemption_id"),
        "request_body": request_body,
        "message": "Account level exemption request body generated successfully"
    }

def generate_product_level_exemption_body(exemption_name: str, claim_verification_state: str, account_number: str, product_name: str) -> dict:
    '''
    Generates request body for product level exemption.
    '''
    print(f"--- Tool: generate_product_level_exemption_body called ---")
    
    if not exemption_name or not claim_verification_state or not account_number or not product_name:
        return {
            "status": "error",
            "error_message": "All fields are required: exemption_name, claim_verification_state, account_number, product_name"
        }
    
    if claim_verification_state not in ["PENDING", "CONFIRMED"]:
        return {
            "status": "error",
            "error_message": "claim_verification_state must be either 'PENDING' or 'CONFIRMED'"
        }
    
    # Verify this is actually a product level exemption
    exemption_info = get_exemption_info(exemption_name)
    if exemption_info.get("status") == "error":
        return exemption_info
    
    if exemption_info.get("exemption_level") != "product_level":
        return {
            "status": "error",
            "error_message": f"{exemption_name} is a {exemption_info.get('exemption_level')} exemption, not product level"
        }
    
    print("Debug - exemption_name input:", exemption_name)
    print("Debug - exemption_info:", exemption_info)
    print("Debug - enum_name:", exemption_info.get("enum_name"))

    request_body = {
        "type": {
            "name": exemption_info.get("enum_name"),
            "applicable_entity_type": exemption_info.get("applicable_entity_type")
        },
        "agency_name": "MOR_DMC",
        "claim_verification_state": claim_verification_state,
        "teammate_created": "collections-chatbot",
        "applied_to_entity": {
            "product_name": product_name,
            "tenant_name": "PAYPAL",
            "debt_id": account_number,
            "account_number": account_number,
            "delinquency_id": "-1"
        }
    }
    
    return {
        "status": "success",
        "exemption_type": "product_level",
        "exemption_id": exemption_info.get("exemption_id"),
        "request_body": request_body,
        "message": "Product level exemption request body generated successfully"
    }