# Collections Chatbot - User Prompt Guide

This guide provides effective prompts and interaction patterns to get the best results from the Collections Chatbot's multi-agent system.

## Getting Started

### Basic Interaction
```
Hello, what can you help me with?
Hello , what can you do
Hello , what can {specific_agent} do ? (after you get a list of valid agents)
```

## Agent-Specific Prompts 

### 🏦 Balances Agent

#### Account Balance Queries
```
What is the balance for account 12345?
Show me collectible amounts for account 98765
Get comprehensive balance view for account 54321
```

#### Currency Conversion
```
Convert 1000 USD to EUR for account 12345
What is 500 GBP in JPY using current rates?
Convert 250.50 INR to USD with reason FX_ON_BALANCE_TRANSFER
```

#### Detailed Balance Information
```
Show me detailed balance data for account 12345
Give me complete breakdown including all sub-balances
I need raw API responses for account 98765
```

### 📋 Exemptions Agent

#### Viewing Exemptions
```
Show me all exemptions for account 12345
Get exemption details for ID 67890
What exemptions are applied to account 54321?
```

#### Querying Exemptions
```
Show me all product level exemptions
What exemptions contain the word "debt"?
List all available exemption levels
Find exemptions for entity type PRODUCT
```

# Creating Exemptions for an account : 
```
1. I want to add exemptions to this account (can specify exemption)
2. Enter valid exemption type and let agent deduce its type
3. Give correct inputs for the Exemption you are updating (product type / IDs)
```

# Updating Exemptions for an account : 
```
1. Fetch active exemptions on the account first
2. Update the exemption via its ID : provide appropriate details for generation of updation body
```

### 🚨 Delinquency Agent

#### Creating Delinquencies
```
Create delinquency for account 12345
Upload delinquency to dropzone for account 54321
```

#### Delinquency Management
```
Show active delinquencies for account 12345
What is the status of delinquency ID 67890?
List all delinquencies for this account
```

### 💳 Chargeoff Agent

#### Chargeoff Operations
```
Remove chargeoff tags from account 12345
Add chargeoff status to account 98765
Show chargeoff history for account 54321
```

#### Tag Management
```
Update chargeoff tags for account 12345
Remove specific chargeoff tag from account 98765
What chargeoff tags are applied to account 54321?
```

### 🔒 Limitations Agent

#### Viewing Limitations
```
Show limitations for account 12345
What restrictions are on account 98765?
Get all limitation details for account 54321
```

#### Managing Limitations
```
Add limitation to account 12345
Remove limitation from account 98765
Update limitation level for account 54321
```

### 🧪 JAWS Agent

#### Test Account Creation
```
Create a test account with USD currency in US
I need a test account in GB with GBP and initial funds 1000
Create account with primary currency EUR, country DE, funds USD:500,EUR:1000
```

#### Adding Funds
```
Add 700 INR to account 12345
Fund account 98765 with 500 USD and -200 GBP
Add funds: USD:1000,EUR:-500 to account 54321
```

## Advanced Prompting Techniques

### Multi-Agent Requests
```
Show me both balance and exemptions for account 12345
I need all information for account 98765 - balances, exemptions, and limitations
Get comprehensive account overview for 54321
```

### Complex Workflows
```
First show me balances for account 12345, then if there's a delinquent amount, create an exemption
Check account 98765 balance, convert any USD amounts to EUR, then show current exemptions
```

### Detailed Analysis Requests
```
Give me detailed breakdown with all API responses for account 12345
Show me complete data structure for balance information
I need raw JSON responses for troubleshooting
```

## Master Commands

### Context Management
```
reset context
start over
ignore previous response
```

### Mode Switching
```
switch mode to detailed
switch mode to summary
debug mode on
```

### Help & Navigation
```
help with commands
explain what you can do
retry that request
```

### Agent Routing
```
route to balances
route to exemptions
route to jaws
route to limitations
route to chargeoff
route to delinquency
```

## Best Practices

### ✅ Effective Prompts
- Be specific with account numbers
- Use exact exemption names when known
- Specify currency codes clearly (USD, EUR, GBP, etc.)
- Request confirmation before making changes
- Ask for detailed data when troubleshooting

### Known Issues and How to Use this bot effectively

- Currently context switching and automatic routing after multiple queries / multi-intent queries is an issue as the LLM focuses more on keywords to find intent and route the user requests. 

- Go through manager agent instructions and try to use keywords / prompt patterns given in it to write prompts with effective user intent. prompt_utils.py is currently being upgraded to allow user to shape prompts dynamically and allow more abstraction for users.

### ❌ Avoid These Patterns

- Vague requests without account numbers
- Mixing multiple unrelated operations
- Using incorrect exemption names
- Requesting operations without confirmation

### 💡 Pro Tips
1. **Start with routing**: Use "route to [agent]" for complex workflows
2. **Request confirmation**: Add "ask for confirmation first" to prevent accidental changes
3. **Use specific amounts**: Always include currency codes with amounts
4. **Chain operations**: Break complex tasks into multiple simple requests
5. **Request details when needed**: Use "show detailed data" for troubleshooting

## Common Use Cases

### Account Investigation
```
route to balances
Show me comprehensive balance view for account 12345 with detailed data
```

### Exemption Management Workflow
```
route to exemptions
Show me all exemptions for account 12345

```
# Creating Exemptions for an account : 
1. I want to add exemptions to this account (can specify exemption)
2. Enter valid exemption type and let agent deduce its type
3. Give correct inputs for the Exemption you are updating (product type / IDs)
```

```
# Updating Exemptions for an account : 
1. Fetch active exemptions on the account first
2. Update the exemption via its ID : provide appropriate details for generation of updation body

```

``` 
### Test Account Setup
```
route to jaws
Create test account with USD in US with initial funds 1000
Add 500 EUR and -200 GBP to account [new_account_number]
```

### Currency Analysis
```
route to balances
Give balance analysis for account 12345
Give active holdings for account number 12345
Show all methods for currency conversion
Convert any USD amounts to EUR using conversion reason : "use valid reason from options"
```

## Error Handling

### When Things Go Wrong
```
retry that request
reset context and start over
route to [specific_agent] to try a different approach

**Currently we DO NOT have the feature that can explicitly route your request to the specified agent but the query goes to manager agent which restarts the process of intent identification and routes the query to the appropriate agent. So you have to give the same prompt 2 times. **
```

### Getting Help
```
help - commands
explain what you can do with [agent_name]
show me available exemption levels
```
