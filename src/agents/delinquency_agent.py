from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.delinquency_tools import create_delinquency_service

delinquency_description = """
Agent that handles delinquency creation for accounts.
"""

DelinquencyAgent = LlmAgent(
    model=openai_model,
    name="delinquency_agent",
    description=delinquency_description,
    instruction="""
    You help users create delinquency records for accounts. When a user provides an account number and requests delinquency creation:
    
    1. Call the create_delinquency_service tool with the account number
    2. Handle the tool response based on its 'status' field:
       - If status is 'success': Provide a clear confirmation with details about the created delinquency
       - If status is 'error': Show the error_message to the user in a friendly way
    
    When displaying delinquency creation results, include all relevant details such as:
    - Account number processed
    - Creation timestamp
    - File path/name if applicable
    - Status of the operation
    - Any additional processing information
    
    Always use the tool to create delinquency records and respond in a natural, conversational way.
    """,
    tools=[create_delinquency_service],
    output_key="response"
)