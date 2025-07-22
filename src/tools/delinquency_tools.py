import csv
import os
import io
import paramiko
import json
from datetime import datetime
import logging
from dotenv import load_dotenv
from mlorchsdk import RaptorCallClient

# Load environment variables
load_dotenv()

# SFTP Connection Configuration
SFTP_CONNECTION_DETAILS = {
    "hostname": "dropzone-int.qa.paypal.com",
    "username": os.getenv("SFTP_USERNAME"),
    "password": os.getenv("SFTP_PASSWORD"),
    "remote_dir": "/risk (batch_risk_collections@paypal.com)/collections/massoca/input",
    "port": 22
}


def create_delinquency_service(account_number: str) -> dict:
    """
    Creates a delinquency CSV file in memory and uploads it to the SFTP dropzone.
    
    Args:
        account_number (str): The account number to create delinquency for
        
    Returns:
        dict: Result of the delinquency creation and upload process
    """
    print(f"--- Tool: create_delinquency_service called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        # Step 1: Generate CSV content in memory
        print("Generating CSV content in memory...")
        csv_result = _generate_delinquency_csv_in_memory({"account_number": account_number, "create_file": True})
        
        if csv_result.get("status") != "success":
            return {
                "status": "error",
                "error_message": f"CSV generation failed: {csv_result.get('message')}",
                "error_details": csv_result
            }
        
        # Step 2: Upload to SFTP dropzone
        print("Uploading CSV file to SFTP dropzone...")
        upload_result = _upload_content_with_paramiko(SFTP_CONNECTION_DETAILS, csv_result)
        
        if upload_result.get("status") != "success":
            return {
                "status": "error",
                "error_message": f"SFTP upload failed: {upload_result.get('message')}",
                "error_details": upload_result
            }
        
        print("Delinquency creation and upload completed successfully.")
        
        # Return success response with all details
        return {
            "status": "success",
            "message": f"Delinquency successfully created and uploaded for account {account_number}",
            "details": {
                "account_number": account_number,
                "filename": csv_result.get("filename"),
                "remote_path": upload_result.get("remote_path"),
                "creation_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "csv_content": csv_result.get("csv_content")
            }
        }
        
    except Exception as e:
        # Error handling and logging
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "account_number": account_number,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        print(f"Delinquency creation failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        # Log the full exception for debugging
        logging.exception(f"create_delinquency_service failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Delinquency creation failed: {e}",
            "error_details": error_details
        }


def _generate_delinquency_csv_in_memory(input_vars: dict) -> dict:
    """
    Helper function: Generates CSV content in-memory and returns it as a dictionary.
    """
    account_number = input_vars.get("account_number")
    create_file = input_vars.get("create_file")

    if not account_number:
        return {"status": "error", "message": "Account number is missing."}
    if not create_file:
        return {"status": "skipped", "message": "File creation skipped as requested."}

    try:
        string_buffer = io.StringIO()
        writer = csv.writer(string_buffer)
        csv_data = [[account_number, "ADHOC_DELINQUENCY", "N"]]
        writer.writerows(csv_data)
        csv_content = string_buffer.getvalue()
        string_buffer.close()

        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"Debug: Timestamp string generated: {timestamp_str}")
        date_str = datetime.now().strftime("%m%d%y")
        filename = f"ADMIN_FLAG_UPDATES_AD_{date_str}.csv"

        return {
            "status": "success",
            "message": f"Successfully generated content for {filename}.",
            "filename": filename,
            "csv_content": csv_content
        }
    except Exception as e:
        return {"status": "error", "message": f"An error occurred during generation: {e}"}


def _upload_content_with_paramiko(sftp_details: dict, file_info: dict) -> dict:
    """
    Helper function: Uploads string content to an SFTP server from an in-memory buffer.
    """
    hostname = sftp_details.get("hostname")
    username = sftp_details.get("username")
    password = sftp_details.get("password")
    port = sftp_details.get("port", 22)
    remote_dir = sftp_details.get("remote_dir", "/")
    
    # Validate required parameters
    if not hostname or not username or not password:
        return {"status": "error", "message": "Missing required SFTP connection parameters (hostname, username, password)"}
    
    remote_target_path = os.path.join(remote_dir, file_info["filename"])

    client = None
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        print(f"Connecting to {hostname}...")
        client.connect(hostname, port=port, username=username, password=password, timeout=15)

        sftp = client.open_sftp()
        print(f"Connection successful. Uploading to: {remote_target_path}")

        bytes_buffer = io.BytesIO(file_info["csv_content"].encode('utf-8'))
        sftp.putfo(bytes_buffer, remote_target_path)

        return {
            "status": "success",
            "message": f"File successfully uploaded to {remote_target_path}",
            "remote_path": remote_target_path
        }
    except Exception as e:
        return {"status": "error", "message": f"An error occurred during SFTP upload: {e}"}
    finally:
        if client:
            client.close()
            print("Connection closed.")


def fetch_active_delinquencies(account_number: str) -> dict:
    """
    Searches for active delinquencies on an account using the PayPal Collections API.
    
    Args:
        account_number (str): The account number to search delinquencies for
        
    Returns:
        dict: Result of the delinquency search
    """
    print(f"--- Tool: fetch_active_delinquencies called for account: {account_number} ---")
    
    # Basic input validation
    if not account_number or not account_number.strip():
        return {
            "status": "error",
            "error_message": "Account number is required and cannot be empty."
        }
    
    try:
        api_url = "https://msmaster.qa.paypal.com:17802/v1/collections/search-delinquencies"
        
        request_body = {
            "tenant_name": "PAYPAL",
            "accounts": [
                {
                    "account_number": account_number
                }
            ],
            "delinquency_statuses": [
                "NEW",
                "IN_PROGRESS"
            ]
        }
        
        headers = {
            "PayPal-Request-Id": f"delinquency-search-{account_number}",
            "Content-Type": "application/json",
            "X-PayPal-Security-Context": f'{{"global_session_id":"c295010b-b0aa-44f0-9d34-a664ab2ce2bd", "actor": {{"account_number": "{account_number}","id": "1413362","user_type":"ADMIN","auth_claims": ["USERNAME","PASSWORD"]}},"subjects": [{{"subject": {{"account_number": "{account_number}","id": "1413362","auth_claims": ["USERNAME","PASSWORD"], "auth_state": "LOGGEDIN"}}}}]}}'
        }

        print(f"Making API request to: {api_url}")
        print(f"Searching delinquencies for account: {account_number}")
        print(f"Request body: {json.dumps(request_body, indent=2)}")

        client = RaptorCallClient(
            url=api_url,
            method='post',
            headers=headers,
            body=request_body
        )

        print("Sending request...")
        response_data = client.send_request()
        print(f"Delinquency search API call successful. Response received.")
        
        return {
            "status": "success",
            "message": f"Successfully retrieved active delinquencies for account {account_number}",
            "account_number": account_number,
            "response_data": response_data
        }
        
    except Exception as e:
        # Error handling and logging
        error_details = {
            "exception_type": type(e).__name__,
            "exception_message": str(e),
            "account_number": account_number,
            "api_url": api_url,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        print(f"Delinquency search failed with exception: {type(e).__name__}")
        print(f"Error details: {error_details}")
        
        # Log the full exception for debugging
        logging.exception(f"fetch_active_delinquencies failed for account {account_number}")
        
        return {
            "status": "error",
            "error_message": f"Delinquency search failed: {e}",
            "error_details": error_details
        }