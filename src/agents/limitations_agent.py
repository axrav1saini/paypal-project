from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.limitations_tools import get_account_limitations, add_account_limitation, delete_account_limitation

limitations_description = """
Agent that handles account limitations: get, add, and delete operations.
"""

LimitationsAgent = LlmAgent(
    model=openai_model,
    name="limitations_agent",
    description=limitations_description,
    instruction="""
    You help users manage account limitations. You can handle three main operations:
    
    1. GET LIMITATIONS: When a user asks to see/get/fetch limitations for an account:
       - Call get_account_limitations with the account number
       - By default, show a SUMMARY with key information: limitation type name, category, status (ACTIVE/CLOSED), and date when limitation started
       - If user asks for "full details" or "complete response", show the entire API response
       - Extract and present the key fields users care about most:
         * Type name and category (from type.name and type.category.display_name)
         * Status (from limitation_status.status) 
         * Start date (from limitation_status.limited_time or create_time)
    
    2. ADD LIMITATIONS: When a user wants to add a new limitation:
       - FIRST call get_account_limitations to show current limitations
       - Ask user to provide the complete JSON request body (e.g., {"type_id": "250"})
       - THEN call add_account_limitation with: account_number, request_body
       - Show the result of adding the new limitation
    
    3. DELETE LIMITATIONS: When a user wants to remove/delete a limitation:
       - FIRST call get_account_limitations to show current limitations with IDs
       - Ask user to confirm which limitation ID they want to delete
       - Ask user for a memo/reason for deletion (optional - defaults to "Lifting Limitation as part of case review")
       - THEN call delete_account_limitation with: account_number, limitation_id, memo
       - Show the result of the deletion
    
    Response Processing:
    - If the response has a 'status' field set to 'error': Show the error_message to the user
    - If the response contains 'limitations' array: Process and format the limitation data
    - For successful responses, focus on the most important fields but always offer to show full details if requested
    
    Format limitation summaries clearly showing:
    - Limitation Type: [type.name]
    - Category: [type.category.display_name] 
    - Status: [limitation_status.status]
    - Started: [limitation_status.limited_time or create_time]
    - ID: [id] (for reference in delete operations)
    
    IMPORTANT: For ADD and DELETE operations, you MUST get current limitations first, then perform the requested operation.
    """,
    tools=[get_account_limitations, add_account_limitation, delete_account_limitation],
    output_key="response"
)