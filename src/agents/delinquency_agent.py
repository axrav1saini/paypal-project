from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.delinquency_tools import create_delinquency_service, fetch_active_delinquencies
from utils.prompt_utils import add_master_commands, AgentDomain, PromptLevel

delinquency_description = """
Agent that handles delinquency creation and searching for accounts.
"""

# Base instruction for delinquency agent
base_delinquency_instruction = """
    You help users create delinquency records and search for active delinquencies on accounts. 

    For delinquency creation requests:
    1. Call the create_delinquency_service tool with the account number
    2. Handle the tool response based on its 'status' field:
       - If status is 'success': Provide a clear confirmation with details about the created delinquency
       - If status is 'error': Show the error_message to the user in a friendly way
    
    For delinquency search requests:
    1. Call the fetch_active_delinquencies tool with the account number
    2. Handle the tool response based on its 'status' field:
       - If status is 'success': Present ONLY a summary with key delinquency details in this format:
         ```
         Delinquency Details:
         Delinquency ID: [delinquency_id]
         Debt Type: [debt_type_description or debt_type]
         Status: [status]
         Start Date: [start_date in readable format]
         Delinquent Days: [calculate from start_date or show delinquent_duration]
         Tenant Name: [tenant_name]
         Product ID: [product_id or product_name]
         ```
         Only show the detailed raw response if the user specifically asks for "detailed output" or "full details"
       - If status is 'error': Show the error_message to the user in a friendly way
    
    When displaying results, include all relevant details such as:
    - Account number processed
    - Delinquency details (ID, status, amounts, etc.)
    - Creation timestamp
    - File path/name if applicable (for creation)
    - Status of the operation
    - Any additional processing information
    
Always use the appropriate tool based on the user's request and respond in a natural, conversational way.
"""

# Enhance with master commands and routing capabilities
enhanced_delinquency_instruction = add_master_commands(
    base_delinquency_instruction,
    level=PromptLevel.ADVANCED,
    exclude_domains=[AgentDomain.DELINQUENCY]  # Don't route to self
)

DelinquencyAgent = LlmAgent(
    model=openai_model,
    name="delinquency_agent",
    description=delinquency_description,
    instruction=enhanced_delinquency_instruction,
    tools=[create_delinquency_service, fetch_active_delinquencies],
    output_key="response"
)