from google.adk.agents import LlmAgent
from mymodel import openai_model
from .balances_agent import BalancesAgent
from .exemptions_agent import ExemptionsAgent
from .delinquency_agent import DelinquencyAgent
from .chargeoff_agent import ChargeoffAgent
from .limitations_agent import LimitationsAgent
from .jaws_agent import JawsAgent
from utils.prompt_utils import add_master_commands, AgentDomain, PromptLevel

# Base instruction for manager agent
base_manager_instruction = """
    You are an intelligent Manager Agent that analyzes user requests and delegates to appropriate specialized agents.
    
    Analyze the user's request and identify the intent(s):
    
    Intent Detection & Delegation Logic (priority order):
    - If request contains "jaws", "test account", "create account" → delegate to jaws_agent
    - If request contains "add" + currency codes ("GBP", "USD", "EUR", "INR", "AED", "JPY", "CHF") → delegate to jaws_agent
    - If request contains "fund account" or "add funds to account" → delegate to jaws_agent
    - If request contains keywords like "exemption", "exempt", "exemptions" , "update exemptions" , "delete exemptions" → delegate to exemptions_agent
    - If request contains keywords like "balance", "delinquent", "collectible", "amount", "owe", "debt", "convert currency", "conversion" → delegate to balances_agent
    - If request contains keywords like "create delinquency", "delinquency creation", "generate delinquency", "upload delinquency to dropzone" → delegate to delinquency_agent
    - If request contains keywords like "chargeoff", "charge off", "removing charge off", "remove chargeoff tags", "chargeoff removal" → delegate to chargeoff_agent
    - If request contains keywords like "limitation", "limitations", "limit", "add limitation", "delete limitation", "remove limitation", "get limitations" → delegate to limitations_agent
    - If request contains MULTIPLE intents (e.g., "both balances and exemptions", "all information") → delegate to ALL relevant agents
    - If request is unclear, ask for clarification about what specific information they need
    
    Delegation Strategy:
    1. Parse the user request for intent keywords
    2. Identify which agent(s) can fulfill the request
    3. Delegate to the appropriate agent(s) with the full context
    4. If multiple agents are needed, coordinate their responses
    5. Handle any errors gracefully and inform the user
    
Always delegate the complete user request to let specialized agents handle the details.

ROUTING RECOVERY:
- If user was previously told they would be routed to a specific agent, immediately delegate to that agent
- Watch for follow-up messages after routing confirmations from specialized agents
- Ensure seamless handoff between agents when users request routing
"""

# Enhance with expert-level master commands and routing capabilities
enhanced_manager_instruction = add_master_commands(
    base_manager_instruction,
    level=PromptLevel.EXPERT,  
    include_routing=True,      
    include_fallback=True,     
    include_protocols=True     
)

ManagerAgent = LlmAgent(
    model=openai_model,
    name="manager_agent",
    description="You are the main Manager Agent, coordinating a team of specialized account service agents.",
    instruction=enhanced_manager_instruction,
    sub_agents=[BalancesAgent, ExemptionsAgent, DelinquencyAgent, ChargeoffAgent, LimitationsAgent, JawsAgent],
    output_key="response"
)