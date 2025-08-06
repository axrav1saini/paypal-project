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
   
   **Note**: The repository contains a complete `src` folder with all agents, tools, and utilities. No additional project initialization is required.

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

4. **Install core dependencies**
   ```bash
   pip install google-adk
   ```
   
   **Troubleshooting**: If you encounter issues with RSA package installation during `pip install google-adk`, refer to this Slack thread for solutions:
   - [RSA Package Installation Fix](https://paypal.slack.com/archives/C08EMFZN2QZ/p1747939286588139)
   
   For detailed Google ADK installation instructions, see:
   - [ADK Installation Guide](https://google.github.io/adk-docs/get-started/installation/)
   - [ADK Quick Start](https://google.github.io/adk-docs/get-started/quickstart/)

5. **Install ML-Orch-SDK (PayPal Internal)**
   Install the specific version required for this project:
   ```bash
   pip install ml_orch_sdk -i https://artifactory.paypalcorp.com/artifactory/api/pypi/paypal-python-all/simple 

   pip install ml_orch_sdk==0.4.5 -i https://artifactory.paypalcorp.com/artifactory/api/pypi/paypal-python-all/simple

   (0.4.5 is the sdk version used while developing this project)
   ```
   
   **Note**: ML-Orch-SDK is PayPal's internal SDK for sending raptor call requests in this project. Version 0.4.5 is the version of the sdk used while developing this project.

6. **Verify installation (optional)**
   ```bash
   pip show google-adk
   pip show ml_orch_sdk
   ```

7. **Set up environment variables**
   Create a `.env` file in the root directory and add your credentials:
   ```bash
   API_KEY=your_api_key_here
   USERNAME=your_username
   PASSWORD=your_password
   ```
   
8. **Run the chatbot**
   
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

For effective interaction with the chatbot and use-case coverage , refer to [PROMPTS.md](PROMPTS.md)


*Note: Agent functionality is actively being developed and improved.*
