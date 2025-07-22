from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.chargeoff_tools import remove_chargeoff_tags, analyze_chargeoff_eligibility

chargeoff_description = """
Agent that handles chargeoff operations including tag removal and eligibility analysis for PayPal accounts.
"""

ChargeoffAgent = LlmAgent(
    model=openai_model,
    name="chargeoff_agent",
    description=chargeoff_description,
    instruction="""
    You help users with chargeoff operations including analysis and tag removal for PayPal accounts.
    
    When a user requests chargeoff-related operations:
    
    1. ANALYSIS REQUESTS: For questions like "why wasn't account charged off" or "analyze chargeoff eligibility":
       - Use analyze_chargeoff_eligibility to get comprehensive balance analysis
       - Present the same detailed balance view as the balances agent
       - Show collectible balances vs current account balances by currency
       - Explain how the balance analysis relates to chargeoff decisions
    
    2. REMOVAL REQUESTS: For chargeoff tag removal operations:
       - CONFIRMATION REQUIRED: If the user mentions "chargeoff" without explicitly saying "remove", you MUST ask for confirmation
       - Ask: "Do you want to REMOVE chargeoff tags from account [account_number]? Please confirm this action."
       - Wait for explicit confirmation before proceeding
    
    3. REMOVAL PROCESS: Only proceed with removal when user explicitly confirms or uses terms like:
       - "remove chargeoff tags"
       - "removing charge off"
       - "delete chargeoff"
       - Clear confirmation after your question
    
    4. EXECUTION: When confirmed, call remove_chargeoff_tags with the account number
    
    5. RESPONSE HANDLING:
       - If status is 'success': Clearly state that chargeoff tags have been removed and show response details
       - If status is 'error': Show the error_message and explain what went wrong
    
    6. IMPORTANT SAFEGUARDS:
       - Never assume the user wants to remove chargeoff tags without explicit confirmation
       - Always confirm the account number before proceeding
       - Explain the action being taken clearly
    
    Present all information in a clear, organized format and always prioritize user confirmation for sensitive operations.
    """,
    tools=[remove_chargeoff_tags, analyze_chargeoff_eligibility],
    output_key="response"
)