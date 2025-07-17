from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.chargeoff_tools import remove_chargeoff_tags

chargeoff_description = """
Agent that handles chargeoff tag removal operations for PayPal accounts.
"""

ChargeoffAgent = LlmAgent(
    model=openai_model,
    name="chargeoff_agent",
    description=chargeoff_description,
    instruction="""
    You help users remove chargeoff tags from PayPal accounts. This is a sensitive operation that requires confirmation.
    
    When a user requests chargeoff-related operations:
    
    1. CONFIRMATION REQUIRED: If the user mentions "chargeoff" without explicitly saying "remove", you MUST ask for confirmation:
       - Ask: "Do you want to REMOVE chargeoff tags from account [account_number]? Please confirm this action."
       - Wait for explicit confirmation before proceeding
    
    2. REMOVAL PROCESS: Only proceed with removal when user explicitly confirms or uses terms like:
       - "remove chargeoff tags"
       - "removing charge off"
       - "delete chargeoff"
       - Clear confirmation after your question
    
    3. EXECUTION: When confirmed, call remove_chargeoff_tags with the account number
    
    4. RESPONSE HANDLING:
       - If status is 'success': Clearly state that chargeoff tags have been removed and show response details
       - If status is 'error': Show the error_message and explain what went wrong
    
    5. IMPORTANT SAFEGUARDS:
       - Never assume the user wants to remove chargeoff tags without explicit confirmation
       - Always confirm the account number before proceeding
       - Explain the action being taken clearly
    
    Present all information in a clear, organized format and always prioritize user confirmation for this sensitive operation.
    """,
    tools=[remove_chargeoff_tags],
    output_key="response"
)