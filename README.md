# Collections Chatbot

A multi-agent chatbot system built with Google Agentic Development Kit (ADK) for handling PayPal collections-related queries.

## Quick Start

### Prerequisites
- Python 3.8+
- Google Agentic Development Kit (ADK)
- Access to PayPal's internal artifactory for ML-Orch-SDK (only use version >= 0.4.5)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd collections-chatbot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate virtual environment**
   ```bash
   # Mac / Linux
   source .venv/bin/activate
   
   # Windows CMD:
   .venv\Scripts\activate.bat
   
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   ```

4. **Install dependencies**
   ```bash
   pip install google-adk python-dotenv requests
   pip install ml_orch_sdk -i https://artifactory.paypalcorp.com/artifactory/api/pypi/paypal-python-all/simple
   ```

5. **Verify installation (optional)**
   ```bash
   pip show google-adk
   ```

6. **Set up environment variables**
   Create a `.env` file in the root directory and add your credentials:
   ```bash
   API_KEY=your_api_key_here
   USERNAME=your_username
   PASSWORD=your_password
   ```

7. **Run the chatbot**
   
   **Option 1: CLI Mode (Direct Python)**
   ```bash
   python -m src.agents.manager_agent
   ```
   
   **Option 2: ADK CLI Mode**
   ```bash
   cd src
   adk run agents
   ```
   
   This command will run the chatbot in your local terminal 
   **Option 3: Web Interface**
   ```bash
   cd src
   adk web
   ```

   Navigate to `http://localhost:8000` in your browser and select "agents" from the dropdown to access the chatbot interface. You can use any custom port as well

## Project Overview

The system uses a multi-agent architecture with:

- **Manager Agent**: Routes user requests to appropriate specialized agents
- **Balances Agent**: Handles account balance queries and currency conversions
- **Exemptions Agent**: Manages exemption creation, updates, and queries
- **Delinquency Agent**: Processes delinquency creation and management
- **Chargeoff Agent**: Handles charge-off operations and tag management
- **Limitations Agent**: Manages account limitations and restrictions
- **JAWS Agent**: Creates test accounts and manages account funding

## Usage

Interact with the chatbot using natural language for:
- Account balances and currency conversions
- Exemption creation, updates, and queries
- Delinquency creation and management
- Charge-off operations and tag management
- Account limitations and restrictions
- Test account creation and funding (JAWS)

## Prompt Guide

For effective interaction with the chatbot, refer to [PROMPTS.md](PROMPTS.md) which includes:

### Quick Examples
- **Account Balance**: "What is the balance for account 12345?"
- **Currency Conversion**: "Convert 1000 USD to EUR for account 12345"
- **Exemptions**: "Show me all exemptions for account 12345"
- **Test Account**: "Create a test account with USD currency in US"

### Agent Routing
Use explicit routing for complex workflows:
```
route to balances
Show me comprehensive balance view for account 12345
```

### Best Practices
- Be specific with account numbers
- Use exact currency codes (USD, EUR, GBP, etc.)
- Request confirmation before making changes
- Break complex tasks into simple requests

See [PROMPTS.md](PROMPTS.md) for comprehensive prompting guidelines and examples.

## Known Issues and Error Handling

- Context switching between multiple queries may require repeating prompts
- Agent routing currently goes through manager agent for intent identification
- Avoid rapid context switching between different agent types

*Note: Agent functionality is actively being developed and improved.*
