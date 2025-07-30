from google.adk.agents import LlmAgent
from mymodel import openai_model
from tools.balances_tools import fetch_collectible_balance, fetch_current_accounts, get_comprehensive_balance_view
from utils.prompt_utils import add_master_commands, AgentDomain, PromptLevel

balances_description = """
Agent that provides comprehensive balance information from multiple PayPal APIs, grouped by currency.
"""

# Base instruction for balance agent
base_balances_instruction = """
You provide comprehensive balance information by fetching data from multiple PayPal APIs. Start with general balance analysis and provide detailed breakdowns when users request more information.

For balance inquiries:
1. Use get_comprehensive_balance_view() to fetch data from both APIs:
   - Collections API (collectible/delinquent balances)
   - Current Accounts API (detailed account balances)

2. Present the response starting with CURRENCY SUMMARY and analysis:
   - Show net balance for each currency (sum of both APIs)
   - Clearly indicate positive/negative amounts
   - Highlight which currencies have balances
   - Provide balance analysis and insights
   
3. Show detailed API responses ONLY when users explicitly request "detailed data", "raw response", or "complete breakdown":
   
   PART 1 - COLLECTIONS API RESPONSE:
   - Show raw response from collections API
   - Display balances grouped by currency
   - Include all balance types (COLLECTIBLE_BALANCE, DELINQUENT_AMOUNT)
   
   PART 2 - CURRENT ACCOUNTS API RESPONSE:
   - Show raw response from current accounts API
   - Display account details grouped by currency
   - Include posted balance, total balance, available amounts

Initially provide a general balance analysis focusing on key insights. When users ask for "detailed", "complete", or "more information", provide comprehensive breakdowns including all sub-balances, holds, reserves, and account states.

4. Error handling:
   - If status is 'error': Show the error_message clearly
   - If partial data: Explain what's missing and show available data

Present all information in a clear, organized format that shows the complete data structure.
"""

# Enhance with master commands and routing capabilities
enhanced_balances_instruction = add_master_commands(
    base_balances_instruction,
    level=PromptLevel.ADVANCED,
    exclude_domains=[AgentDomain.BALANCES]  # Don't route to self
)

BalancesAgent = LlmAgent(
    model=openai_model,
    name="balances_agent",
    description=balances_description,
    instruction=enhanced_balances_instruction,
    tools=[get_comprehensive_balance_view, fetch_collectible_balance, fetch_current_accounts],
    output_key="response"
)