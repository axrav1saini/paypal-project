import requests
import logging
import json
from datetime import datetime, timedelta
from typing import Union
from mlorchsdk import RaptorCallClient
from tools.delinquency_tools import fetch_active_delinquencies
  
def fetch_exemptions_service(account_number: str) -> Union[dict, list, str]:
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

def query_exemptions_by_criteria(level: str = "", entity_type: str = "", search_term: str = "") -> dict:
    '''
    Queries exemptions by various criteria like level, entity type, or search term.
    
    Args:
        level: Filter by exemption level (account_level, product_level, delinquency_level)
        entity_type: Filter by applicable entity type (PRODUCT, DEBTOR_TENANT_ACCOUNT, DELINQUENCY)
        search_term: Search in exemption names (partial matching)
    
    Returns:
        Dictionary with matching exemptions and their details
    '''
    print(f"--- Tool: query_exemptions_by_criteria called ---")
    print(f"Level filter: {level}, Entity type filter: {entity_type}, Search term: {search_term}")
    
    matching_exemptions = []
    
    for exemption_name, exemption_data in COLLECTION_EXEMPTIONS.items():
        # Skip duplicate entries (like ASSIGNED_TO_DMC alias)
        if exemption_name == "ASSIGNED_TO_DMC":
            continue
            
        match = True
        
        # Filter by level
        if level and exemption_data["level"] != level:
            match = False
        
        # Filter by entity type
        if entity_type and exemption_data["applicable_entity_type"] != entity_type:
            match = False
        
        # Search in exemption name
        if search_term and search_term.upper() not in exemption_name:
            match = False

        if match:
            matching_exemptions.append({
                "name": exemption_name,
                "id": exemption_data["id"],
                "level": exemption_data["level"],
                "entity_type": exemption_data["applicable_entity_type"],
                "enum_name": exemption_data["enum_name"]
            })
    
    # Sort by ID for consistent ordering
    matching_exemptions.sort(key=lambda x: int(x["id"]))
    
    # Group by level for better presentation
    grouped_by_level = {}
    for exemption in matching_exemptions:
        level_key = exemption["level"]
        if level_key not in grouped_by_level:
            grouped_by_level[level_key] = []
        grouped_by_level[level_key].append(exemption)
    
    # Create summary statistics
    total_count = len(matching_exemptions)
    level_counts = {level: len(exemptions) for level, exemptions in grouped_by_level.items()}
    
    return {
        "status": "success",
        "total_exemptions": total_count,
        "level_counts": level_counts,
        "exemptions_by_level": grouped_by_level,
        "all_exemptions": matching_exemptions,
        "filters_applied": {
            "level": level or "all",
            "entity_type": entity_type or "all", 
            "search_term": search_term or "none"
        },
        "message": f"Found {total_count} exemptions matching the criteria"
    }

def list_all_exemption_levels() -> dict:
    '''
    Returns all available exemption levels and their counts.
    '''
    print(f"--- Tool: list_all_exemption_levels called ---")
    
    levels = {}
    
    for exemption_name, exemption_data in COLLECTION_EXEMPTIONS.items():
        # Skip duplicate entries
        if exemption_name == "ASSIGNED_TO_DMC":
            continue
            
        level = exemption_data["level"]
        if level not in levels:
            levels[level] = {
                "count": 0,
                "exemptions": [],
                "entity_types": set()
            }
        
        levels[level]["count"] += 1
        levels[level]["exemptions"].append({
            "name": exemption_name,
            "id": exemption_data["id"],
            "enum_name": exemption_data["enum_name"]
        })
        levels[level]["entity_types"].add(exemption_data["applicable_entity_type"])
    
    # Convert sets to lists for JSON serialization
    for level_data in levels.values():
        level_data["entity_types"] = list(level_data["entity_types"])
        # Sort exemptions by ID
        level_data["exemptions"].sort(key=lambda x: int(x["id"]))
    
    return {
        "status": "success",
        "available_levels": list(levels.keys()),
        "level_details": levels,
        "total_exemptions": sum(data["count"] for data in levels.values()),
        "message": "Retrieved all exemption levels and their details"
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

def create_account_level_exemption(exemption_name: str, claim_verification_state: str, account_number: str) -> dict:
    '''
    Creates an account level exemption by generating request body and making API call.
    '''
    print(f"--- Tool: create_account_level_exemption called for account: {account_number} ---")
    
    # Generate request body first
    body_result = generate_account_level_exemption_body(exemption_name, claim_verification_state, account_number)
    
    if body_result.get("status") != "success":
        return body_result
    
    request_body = body_result.get("request_body")
    
    try:
        api_url = "https://msmaster.qa.paypal.com:32526/v1/collections/exemptions"
        
        headers = {
            "X-PayPal-Security-Context": f'{{"actor": {{"auth_claims": [],"account_number": "{account_number}","party_id": "{account_number}","user_type": "API_CALLER"}},"scopes": ["*"],"subjects": [{{"subject": {{"auth_claims": [],"account_number": "{account_number}","party_id": "{account_number}","user_type": "API_CALLER"}},"features": []}}]}}',
            "Content-Type": "application/json",
            "PayPal-Request-Id": f"{account_number}_{exemption_name.replace(' ', '_')}"
        }
        
        print(f"Making POST request to create account level exemption: {exemption_name}")
        print(f"Request body generated for account: {account_number}")
        
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=request_body
        )
        
        response_data = client.send_request()
        print(f"Account level exemption creation API call successful")
        
        return {
            "status": "success",
            "message": f"Account level exemption '{exemption_name}' created successfully for account {account_number}",
            "exemption_type": "account_level",
            "response_data": response_data
        }
        
    except Exception as e:
        return _handle_exemption_error(e, "account level exemption", {
            "api_url": api_url,
            "account_number": account_number,
            "exemption_name": exemption_name
        })

def generate_delinquency_level_exemption_body(exemption_name: str, claim_verification_state: str, account_number: str, product_name: str, delinquency_id: str) -> dict:
    '''
    Generates request body for delinquency level exemption.
    '''
    print(f"--- Tool: generate_delinquency_level_exemption_body called ---")
    
    if not exemption_name or not claim_verification_state or not account_number or not product_name or not delinquency_id:
        return {
            "status": "error",
            "error_message": "All fields are required: exemption_name, claim_verification_state, account_number, product_name, delinquency_id"
        }
    
    if claim_verification_state not in ["PENDING", "CONFIRMED"]:
        return {
            "status": "error",
            "error_message": "claim_verification_state must be either 'PENDING' or 'CONFIRMED'"
        }
    
    exemption_info = get_exemption_info(exemption_name)
    if exemption_info.get("status") == "error":
        return exemption_info
    
    if exemption_info.get("exemption_level") != "delinquency_level":
        return {
            "status": "error",
            "error_message": f"{exemption_name} is a {exemption_info.get('exemption_level')} exemption, not delinquency level"
        }
    
    # Validate the delinquency ID
    validation_result = validate_delinquency_id(account_number, delinquency_id)
    if validation_result.get("status") != "success":
        return validation_result
    
    print("Debug - exemption_name input:", exemption_name)
    print("Debug - exemption_info:", exemption_info)
    print("Debug - enum_name:", exemption_info.get("enum_name"))

    request_body = {
        "type": {
            "name": exemption_info.get("enum_name"),
            "applicable_entity_type": exemption_info.get("applicable_entity_type")
        },
        "claim_verification_state": claim_verification_state,
        "teammate_created": "collections-chatbot",
        "applied_to_entity": {
            "delinquency_id": delinquency_id,
            "product_name": product_name,
            "tenant_name": "PAYPAL",
            "debt_id": account_number,
            "account_number": account_number
        }
    }
    
    return {
        "status": "success",
        "exemption_type": "delinquency_level",
        "exemption_id": exemption_info.get("exemption_id"),
        "request_body": request_body,
        "message": "Delinquency level exemption request body generated successfully"
    }

def create_product_level_exemption(exemption_name: str, claim_verification_state: str, account_number: str, product_name: str) -> dict:
    '''
    Creates a product level exemption by generating request body and making API call.
    '''
    print(f"--- Tool: create_product_level_exemption called for account: {account_number} ---")
    
    # Generate request body first
    body_result = generate_product_level_exemption_body(exemption_name, claim_verification_state, account_number, product_name)
    
    if body_result.get("status") != "success":
        return body_result
    
    request_body = body_result.get("request_body")
    
    try:
        api_url = "https://msmaster.qa.paypal.com:32526/v1/collections/exemptions/"
        
        headers = {
            "X-PayPal-Security-Context": f'{{"global_session_id":"c295010b-b0aa-44f0-9d34-a664ab2ce2bd", "actor": {{"account_number": "{account_number}","id": "934","user_type":"ADMIN","auth_claims": ["USERNAME","PASSWORD"]}},"subjects": [{{"subject": {{"account_number": "{account_number}","id": "1413362","auth_claims": ["USERNAME","PASSWORD"], "auth_state": "LOGGEDIN"}}}}]}}',
            "Content-Type": "application/json",
            "PayPal-Request-Id": f"{account_number}_{exemption_name.replace(' ', '_')}_product"
        }
        
        print(f"Making POST request to create product level exemption: {exemption_name}")
        print(f"Request body generated for account: {account_number}, product: {product_name}")
        
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=request_body
        )
        
        response_data = client.send_request()
        print(f"Product level exemption creation API call successful")
        
        return {
            "status": "success",
            "message": f"Product level exemption '{exemption_name}' created successfully for account {account_number}",
            "exemption_type": "product_level",
            "response_data": response_data
        }
        
    except Exception as e:
        return _handle_exemption_error(e, "product level exemption", {
            "api_url": api_url,
            "account_number": account_number,
            "exemption_name": exemption_name,
            "product_name": product_name
        })

def validate_delinquency_id(account_number: str, delinquency_id: str) -> dict:
    '''
    Validates if a delinquency ID exists in active delinquencies for an account.
    Returns all active delinquencies if validation fails.
    '''
    print(f"--- Tool: validate_delinquency_id called for account: {account_number}, delinquency_id: {delinquency_id} ---")
    
    if not account_number or not delinquency_id:
        return {
            "status": "error",
            "error_message": "Both account_number and delinquency_id are required"
        }
    
    # Fetch active delinquencies
    delinquencies_result = fetch_active_delinquencies(account_number)
    
    if delinquencies_result.get("status") != "success":
        return {
            "status": "error",
            "error_message": f"Failed to fetch active delinquencies: {delinquencies_result.get('error_message')}",
            "error_details": delinquencies_result
        }
    
    # Extract delinquency information from response
    response_data = delinquencies_result.get("response_data", {})
    delinquency_data = response_data.get("delinquency_data", [])
    
    if not delinquency_data:
        return {
            "status": "error",
            "error_message": f"No active delinquencies found for account {account_number}",
            "active_delinquencies": []
        }
    
    # Build list of active delinquencies with details
    active_delinquencies = []
    valid_delinquency_ids = []
    
    for delinquency in delinquency_data:
        delinquency_info = delinquency.get("delinquency", {})
        del_id = delinquency_info.get("id")
        if del_id:
            valid_delinquency_ids.append(str(del_id))
            active_delinquencies.append({
                "delinquency_id": str(del_id),
                "product_name": delinquency_info.get("product_name"),
                "status": delinquency_info.get("status"),
                "delinquent_amount": delinquency_info.get("delinquent_amount", {})
            })
    
    # Check if provided delinquency_id is valid
    if str(delinquency_id) in valid_delinquency_ids:
        return {
            "status": "success",
            "message": f"Delinquency ID {delinquency_id} is valid for account {account_number}",
            "is_valid": True,
            "delinquency_id": delinquency_id
        }
    else:
        return {
            "status": "error",
            "error_message": f"Delinquency ID {delinquency_id} is not valid for account {account_number}",
            "is_valid": False,
            "provided_delinquency_id": delinquency_id,
            "active_delinquencies": active_delinquencies,
            "total_active_delinquencies": len(active_delinquencies),
            "message": f"Please use one of the {len(active_delinquencies)} active delinquency IDs listed above"
        }

def create_delinquency_level_exemption(exemption_name: str, claim_verification_state: str, account_number: str, product_name: str, delinquency_id: str) -> dict:
    '''
    Creates a delinquency level exemption by generating request body and making API call.
    '''
    print(f"--- Tool: create_delinquency_level_exemption called for account: {account_number} ---")
    
    body_result = generate_delinquency_level_exemption_body(exemption_name, claim_verification_state, account_number, product_name, delinquency_id)
    
    if body_result.get("status") != "success":
        return body_result
    
    request_body = body_result.get("request_body")
    
    try:
        api_url = "https://msmaster.qa.paypal.com:32526/v1/collections/exemptions/"
        
        headers = {
            "X-PayPal-Security-Context": f'{{"actor" : {{"auth_claims" : [ ],"account_number" : "{account_number}","party_id" : "{account_number}","user_type" : "API_CALLER"}},"scopes" : [ "*" ],"subjects" : [ {{"subject" : {{"auth_claims" : [ ],"account_number" : "{account_number}","party_id" : "{account_number}","user_type" : "API_CALLER"}},"features" : [ ]}} ]}}',
            "Content-Type": "application/json",
            "PayPal-Request-Id": f"{account_number}_{exemption_name.replace(' ', '_')}_delinquency"
        }
        
        print(f"Making POST request to create delinquency level exemption: {exemption_name}")
        print(f"Request body generated for account: {account_number}, product: {product_name}, delinquency_id: {delinquency_id}")
        
        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=request_body
        )
        
        response_data = client.send_request()
        print(f"Delinquency level exemption creation API call successful")
        
        return {
            "status": "success",
            "message": f"Delinquency level exemption '{exemption_name}' created successfully for account {account_number}",
            "exemption_type": "delinquency_level",
            "response_data": response_data
        }
        
    except Exception as e:
        return _handle_exemption_error(e, "delinquency level exemption", {
            "api_url": api_url,
            "account_number": account_number,
            "exemption_name": exemption_name,
            "product_name": product_name,
            "delinquency_id": delinquency_id
        })

def _handle_exemption_error(exception, exemption_type: str, context_data: dict) -> dict:
    '''
    Centralized error handling for all exemption operations.
    Extracts server response and formats error details consistently.
    '''
    # Extract server response from exception
    server_response = _extract_server_response(exception)
    
    # Build error details with provided context
    error_details = {
        "exception_type": type(exception).__name__,
        "exception_message": str(exception),
        **context_data  # Merge in the context data (api_url, account_number, etc.)
    }
    
    # Log the error
    print(f"{exemption_type} creation failed: {type(exception).__name__}")
    print(f"Error details: {error_details}")
    logging.exception(f"{exemption_type} creation failed")
    
    return {
        "status": "error",
        "error_message": f"Failed to create {exemption_type}: {exception}",
        "error_details": error_details,
        "server_response": server_response
    }

def _extract_server_response(exception):
    '''
    Helper function to extract server response from various exception types.
    Returns None if no response can be extracted.
    '''
    try:
        # Try different methods to extract response body
        exception_str = str(exception)
        
        # Method 1: Look for JSON in exception string
        import re
        import json
        json_match = re.search(r'\{.*?"name".*?\}', exception_str, re.DOTALL)
        if json_match:
            response_text = json_match.group(0)
            return json.loads(response_text)
        
        # Method 2: Check if exception has response attribute
        if hasattr(exception, 'response'):
            response_obj = getattr(exception, 'response')
            if hasattr(response_obj, 'text'):
                return json.loads(getattr(response_obj, 'text'))
            elif hasattr(response_obj, 'content'):
                content = getattr(response_obj, 'content')
                return json.loads(content.decode('utf-8') if content else '{}')
        
        return None
        
    except Exception:
        return None

def get_exemption_by_id(exemption_id: str, account_number: str = "") -> dict:
    '''
    Gets exemption details by exemption ID using GET request.
    
    Args:
        exemption_id: The ID of the exemption to fetch
        account_number: Account number for security context (optional, defaults to placeholder)
    
    Returns:
        Dictionary with status and exemption data
    '''
    print(f"--- Tool: get_exemption_by_id called for exemption ID: {exemption_id} ---")
    
    # Basic input validation
    if not exemption_id or not exemption_id.strip():
        return {
            "status": "error",
            "error_message": "Exemption ID is required and cannot be empty."
        }
    
    # Use provided account_number or default placeholder for security context
    if not account_number or not account_number.strip():
        account_number = "1413362"  # Default placeholder for security context
    
    try:
        api_url = f"https://msmaster.qa.paypal.com:32526/v1/collections/exemptions/{exemption_id}"
        
        print(f"Making GET request to fetch exemption details: {api_url}")
        
        # Security context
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
        
        # Instantiate the RaptorCallClient for GET request
        client = RaptorCallClient(
            url=api_url,
            method='get',
            headers={
                'X-PayPal-Security-Context': json.dumps(security_context),
                'Content-Type': 'application/json'
            }
        )
        
        # Send the GET request
        print("Sending GET request to fetch exemption details...")
        response_data = client.send_request()
        print(f"Get exemption details call successful. Response received.")
        
        # Extract account number from response for validation (handle different response types)
        extracted_account_number = None
        if isinstance(response_data, dict):
            applied_to_entity = response_data.get("applied_to_entity", {})
            extracted_account_number = applied_to_entity.get("account_number")
        
        result = {
            "status": "success",
            "data": response_data,
            "exemption_id": exemption_id,
            "operation": "get_exemption_by_id"
        }
        
        # Add extracted account number to result
        if extracted_account_number:
            result["extracted_account_number"] = extracted_account_number
            
        return result
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        print(f"Get exemption details call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"get_exemption_by_id failed for exemption ID {exemption_id}")
        
        return {
            "status": "error",
            "error_message": f"Get exemption details call failed: {e}",
            "error_details": error_details,
            "exemption_id": exemption_id,
            "operation": "get_exemption_by_id"
        }

def generate_exemption_update_body(
    exemption_name: str,
    exemption_id: str,
    account_number: str = "",
    start_date: str = "",
    end_date: str = "",
    claim_verification_state: str = "",
    status: str = "",
    teammate_updated: str = ""
) -> dict:
    '''
    Generates request body for updating an exemption.
    Uses exemption name to get type ID from static enum.
    Sets default values for dates and other fields.
    '''
    print(f"--- Tool: generate_exemption_update_body called for exemption: {exemption_name} ---")
    
    if not exemption_name:
        return {
            "status": "error",
            "error_message": "Exemption name is required"
        }
    
    # Get exemption info from static mapping
    exemption_info = get_exemption_info(exemption_name)
    if exemption_info.get("status") == "error":
        return exemption_info
    
    # Set default values
    if not start_date:
        start_date = datetime.now().strftime("%Y-%m-%d")
    if not end_date:
        end_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    if not claim_verification_state:
        claim_verification_state = "PENDING"
    if not status:
        status = "INACTIVE"
    if not teammate_updated:
        teammate_updated = "collections-chatbot"
    
    # Account number will always be present
    debt_id = account_number
    acc_number = account_number
    
    # Build the update body
    update_body = {
        "id": exemption_id,
        "type": {
            "id": exemption_info.get("exemption_id"),
            "name": exemption_info.get("enum_name"),
            "applicable_entity_type": exemption_info.get("applicable_entity_type"),
            "exempted_treatments": ["NOTIFICATION"]
        },
        "start_date": start_date,
        "end_date": end_date,
        "claim_verification_state": claim_verification_state,
        "status": status,
        "teammate_updated": teammate_updated,
        "applied_to_entity": {
            "product_name": "STANDARD_BALANCE_ACCOUNT",
            "tenant_name": "PAYPAL",
            "debt_id": debt_id,
            "account_number": acc_number
        },
        "agency_name": "MOR_DMC"
    }
    
    return {
        "status": "success",
        "request_body": update_body,
        "exemption_type_id": exemption_info.get("exemption_id"),
        "message": f"Update request body generated for {exemption_name}"
    }

def update_exemption(
    exemption_id: str,
    start_date: str = "",
    end_date: str = "",
    claim_verification_state: str = "",
    status: str = "",
    teammate_updated: str = ""
) -> dict:
    '''
    Updates an exemption using PUT request to collections exemptions API.
    First fetches existing exemption details to get name and account info.
    
    Args:
        exemption_id: The ID of the exemption to update
        start_date: Optional start date (defaults to today)
        end_date: Optional end date (defaults to 30 days from today)
        claim_verification_state: Optional verification state (defaults to PENDING)
        status: Optional status (defaults to INACTIVE)
        teammate_updated: Optional teammate name (defaults to collections-chatbot)
    
    Returns:
        Dictionary with status and response data
    '''
    print(f"--- Tool: update_exemption called for exemption ID: {exemption_id} ---")
    
    # Basic input validation
    if not exemption_id or not exemption_id.strip():
        return {
            "status": "error",
            "error_message": "Exemption ID is required and cannot be empty."
        }
    
    # First, fetch existing exemption details
    print(f"Fetching existing exemption details for ID: {exemption_id}")
    exemption_details = get_exemption_by_id(exemption_id)
    
    if exemption_details.get("status") != "success":
        return {
            "status": "error",
            "error_message": f"Failed to fetch exemption details: {exemption_details.get('error_message')}",
            "error_details": exemption_details
        }
    
    # Extract exemption data from the response
    exemption_data = exemption_details.get("data", {})
    exemption_type = exemption_data.get("type", {})
    applied_to_entity = exemption_data.get("applied_to_entity", {})
    
    # Extract exemption name and account number from the response
    exemption_name = exemption_type.get("name", "")
    account_number = applied_to_entity.get("account_number", "")
    
    if not exemption_name:
        return {
            "status": "error",
            "error_message": "Could not extract exemption name from existing exemption data"
        }
    
    if not account_number:
        return {
            "status": "error", 
            "error_message": "Could not extract account number from existing exemption data"
        }
    
    print(f"Extracted exemption name: {exemption_name}, account number: {account_number}")
    
    # Generate request body using the dedicated function
    body_result = generate_exemption_update_body(
        exemption_name=exemption_name,
        exemption_id=exemption_id,
        account_number=account_number,
        start_date=start_date,
        end_date=end_date,
        claim_verification_state=claim_verification_state,
        status=status,
        teammate_updated=teammate_updated
    )
    
    if body_result.get("status") != "success":
        return body_result
    
    exemption_data = body_result.get("request_body")
    
    try:
        api_url = f"https://msmaster.qa.paypal.com:32526/v1/collections/exemptions/{exemption_id}"
        
        print(f"Making update exemption PUT request to: {api_url}")
        
        # Security context using provided account number
        security_context = {
            "global_session_id": "c295010b-b0aa-44f0-9d34-a664ab2ce2bd",
            "actor": {
                "account_number": account_number,
                "id": "934",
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
        
        # Instantiate the RaptorCallClient for PUT request
        client = RaptorCallClient(
            url=api_url,
            method='put',
            headers={
                'X-PayPal-Security-Context': json.dumps(security_context),
                'Content-Type': 'application/json',
                'Prefer': 'representation'
            },
            body=exemption_data
        )
        
        # Send the PUT request to update exemption
        print("Sending update exemption PUT request...")
        response_data = client.send_request()
        print(f"Update exemption PUT call successful. Response received.")
        
        return {
            "status": "success",
            "data": response_data,
            "exemption_id": exemption_id,
            "operation": "update_exemption"
        }
        
    except Exception as e:
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e)
        }
        
        print(f"Update exemption PUT call failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        logging.exception(f"update_exemption failed for exemption ID {exemption_id}")
        
        return {
            "status": "error",
            "error_message": f"Update exemption PUT call failed: {e}",
            "error_details": error_details,
            "exemption_id": exemption_id,
            "operation": "update_exemption"
        }

