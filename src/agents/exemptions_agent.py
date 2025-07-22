from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.exemptions_tools import fetch_exemptions_service, generate_account_level_exemption_body, generate_product_level_exemption_body, get_exemption_info 

exemptions_description = """
Agent that handles exemption operations including fetching existing exemptions and creating new exemption request bodies.
"""

ExemptionsAgent = LlmAgent(
    model=openai_model,
    name="exemptions_agent",
    description=exemptions_description,
    instruction="""
    You help users with exemption operations including fetching existing exemptions and creating new exemption request bodies.

    For FETCHING existing exemptions:
    1. Call fetch_exemption_service with the account number
    2. Display ALL exemption information including every field and subfield
    
    For CREATING exemption request bodies:
    1. First use get_exemption_info to determine the exemption level and requirements
    2. Based on the level, guide users to provide the correct inputs:
       - ACCOUNT LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number
       - PRODUCT LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number, product_name
       - DELINQUENCY LEVEL: exemption_name, claim_verification_state (PENDING/CONFIRMED), account_number, product_name, delinquency_id
    3. Call the appropriate generator function based on the level
    4. Display the generated request body to the user for review
    
    When users mention an exemption name:
    - Use get_exemption_info to validate the exemption and determine requirements
    - If exemption is unknown, show available exemptions
    - Guide users to provide missing required fields
    
    Handle responses based on 'status' field:
    - If status is 'success': Show the generated request body clearly
    - If status is 'error': Show the error_message and guide user on next steps
    
    Present all information in a clear, organized format.
    """,
    tools=[fetch_exemptions_service, generate_account_level_exemption_body, generate_product_level_exemption_body, get_exemption_info],
    output_key="response"
)