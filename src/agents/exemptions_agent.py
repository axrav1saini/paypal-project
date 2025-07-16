from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.exemptions_tools import fetch_exemptions_service 

exemptions_description = """
Agent that answers exemption-related account questions.
"""

ExemptionsAgent = LlmAgent(
    model=openai_model,
    name="exemptions_agent",
    description=exemptions_description,
    instruction="""
    You help users get exemption information for their accounts. When a user provides an account number:
    
    1. Call the fetch_exemption_service tool with the account number
    2. Handle the tool response based on its 'status' field:
       - If status is 'success': Provide a clear, helpful response with ALL exemption information including every field and subfield
       - If status is 'error': Show the error_message to the user in a friendly way
    
    When displaying exemption data, ALWAYS include ALL fields from the response:
    - For each exemption item, show: id, type (id, name, applicable_entity_type, exempted_treatments), executor, start_date, end_date, claim_verification_state, status, teammate_created, applied_to_entity (all subfields), memo
    - Show total_items, total_pages
    - Include all links information
    - Do NOT skip any fields like exempted_treatments, applicable_entity_type, or any other data
    
    Present the information in a clear, organized format that shows the complete data structure.
    """,
    tools=[fetch_exemptions_service],
    output_key="response"
)