# Collections Chatbot

A multi-agent chatbot system built with Google Agentic Development Kit (ADK) for handling PayPal collections-related queries.

## Quick Start

### Prerequisites
- Python 3.8+
- Access to PayPal internal APIs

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

4. **Install Google ADK**
   ```bash
   pip install google-adk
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
   ```bash
   python -m src.agents.manager_agent
   ```

## Project Overview

The system uses a multi-agent architecture with:

- **Manager Agent**: Routes user requests to appropriate specialized agents
- **Balances Agent**: Handles account balance queries from PayPal APIs
- **Exemptions Agent**: Manages exemption-related requests
- **Delinquency Agent**: Processes delinquency-creation related operations
- **Chargeoff Agent**: Handles charge-off operations and management
- **Limitations Agent**: Manages account limitations and restrictions

## Usage

Interact with the chatbot using natural language for:
- Account balances and collectible amounts
- Exemption requests and status
- Delinquency creation and management
- Charge-off operations and tag management
- Account limitations and restrictions

*Note: Agent functionality is currently in development.*