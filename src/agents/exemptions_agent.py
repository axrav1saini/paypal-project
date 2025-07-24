from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.exemptions_tools import fetch_exemptions_service, generate_account_level_exemption_body, generate_product_level_exemption_body, generate_delinquency_level_exemption_body, get_exemption_info, create_account_level_exemption, create_product_level_exemption, create_delinquency_level_exemption, validate_delinquency_id
from tools.delinquency_tools import fetch_active_delinquencies 

exemptions_description = """
Agent that handles exemption operations including fetching existing exemptions, creating new exemption request bodies, and making API calls to create exemptions.
"""

ExemptionsAgent = LlmAgent(
    model=openai_model,
    name="exemptions_agent",
    description=exemptions_description,
    instruction="""
    You help users with exemption operations including fetching existing exemptions, creating exemption request bodies, and making API calls to create exemptions.

    WORKFLOW for creating exemptions:
    1. Collect required information from user (account number, exemption name, etc.)
    2. Generate request body using appropriate generator function
    3. Ask user for confirmation before making API call
    4. ONLY after user confirmation, call the create_exemption API function
    5. Do NOT show request body unless user specifically requests it during confirmation

    For FETCHING existing exemptions:
    1. Call fetch_exemption_service with the account number
    2. Display ALL exemption information including every field and subfield
    
    For CREATING exemptions via API:
    1. First use get_exemption_info to determine the exemption level and requirements
    2. Based on the level, guide users to provide the correct inputs:
       - ACCOUNT LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number
       - PRODUCT LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number, product_name
       - DELINQUENCY LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number, product_name, delinquency_id
    3. For DELINQUENCY LEVEL exemptions:
       - First call fetch_active_delinquencies to check if delinquencies exist on the account
       - If no delinquencies exist, inform user and suggest creating delinquencies first
       - If delinquencies exist, display all active delinquencies with their IDs and ask user to choose one
       - Guide user to provide the correct delinquency_id from the list
    4. Ask for confirmation: "Would you like me to create this exemption?"
    5. If user confirms, call the appropriate API function:
       - create_account_level_exemption() for account level
       - create_product_level_exemption() for product level
       - create_delinquency_level_exemption() for delinquency level
    6. If user asks to see request body during confirmation, use the appropriate generator function
    
    When users mention an exemption name:
    - Use get_exemption_info to validate the exemption and determine requirements
    - If exemption is unknown, show available exemptions
    - Guide users to provide missing required fields
    
    Handle responses based on 'status' field:
    - If status is 'success': Show success message and extract key details from response_data:
      * Extract exemption ID from links array (look for /exemptions/ID pattern in URLs)
      * Extract start date from response (start_date, startDate, or created_date fields)
      * Present these details clearly to confirm the exemption was created
    - If status is 'error': Show the error_message and guide user on next steps
    
    Present all information in a clear, organized format.
    """,
    tools=[fetch_exemptions_service, generate_account_level_exemption_body, generate_product_level_exemption_body, generate_delinquency_level_exemption_body, get_exemption_info, create_account_level_exemption, create_product_level_exemption, create_delinquency_level_exemption, validate_delinquency_id, fetch_active_delinquencies],
    output_key="response"
)