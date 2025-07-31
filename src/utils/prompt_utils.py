"""
Advanced Prompt Engineering Utilities

Dynamic prompt management system for intelligent agent routing and master command handling.
Designed for scalable, maintainable, and user-friendly AI agent interactions.
"""

from typing import List, Optional, Dict
from enum import Enum

class PromptLevel(Enum):
    """Defines different levels of master prompt functionality"""
    BASIC = "basic"
    ADVANCED = "advanced" 
    EXPERT = "expert"

class AgentDomain(Enum):
    """Available agent domains for routing"""
    BALANCES = "balances"
    EXEMPTIONS = "exemptions"
    LIMITATIONS = "limitations"
    CHARGEOFF = "chargeoff"
    DELINQUENCY = "delinquency"
    JAWS = "jaws"
    MANAGER = "manager"

def get_routing_commands(exclude_domains: Optional[List[AgentDomain]] = None) -> str:
    """
    Generate dynamic routing commands based on available domains.
    
    Args:
        exclude_domains: List of domains to exclude from routing options
        
    Returns:
        Formatted routing commands string
    """
    domains = list(AgentDomain)
    if exclude_domains:
        domains = [d for d in domains if d not in exclude_domains]
    
    routing_commands = []
    for domain in domains:
        routing_commands.append(f'- "route to {domain.value}" → redirect to {domain.value} operations')
    
    return f"""
INTELLIGENT ROUTING COMMANDS:
{chr(10).join(routing_commands)}
"""

def get_master_commands(level: PromptLevel = PromptLevel.ADVANCED) -> str:
    """
    Generate master commands based on sophistication level.
    
    Args:
        level: Level of command sophistication to include
        
    Returns:
        Formatted master commands string
    """
    basic_commands = [
        '"reset context" → clear previous conversation context',
        '"explain what you can do" → list your capabilities',
        '"help with commands" → show available master commands'
    ]
    
    advanced_commands = basic_commands + [
        '"retry that request" → attempt previous request again',
        '"ignore previous response" → disregard last output and restart',
        '"switch mode to [detailed/summary]" → change response verbosity',
        '"start over" → fresh start, ignore conversation history'
    ]
    
    expert_commands = advanced_commands + [
        '"force use tool [tool_name]" → explicitly call specific tool',
        '"debug mode on/off" → toggle detailed execution logging',
        '"simulate response for [scenario]" → test hypothetical scenarios',
        '"escalate to human" → request human intervention'
    ]
    
    command_map = {
        PromptLevel.BASIC: basic_commands,
        PromptLevel.ADVANCED: advanced_commands,
        PromptLevel.EXPERT: expert_commands
    }
    
    commands = command_map[level]
    formatted_commands = [f"- {cmd}" for cmd in commands]
    
    return f"""
MASTER COMMAND INTERFACE (Level: {level.value.upper()}):
{chr(10).join(formatted_commands)}
"""

def get_fallback_handling() -> str:
    """Generate intelligent fallback handling instructions."""
    return """
INTELLIGENT FALLBACK HANDLING:
When user expresses frustration or indicates incorrect responses:
1. Acknowledge the issue professionally: "I understand this isn't what you needed."
2. Offer specific clarification: "Could you clarify if you need [option A] or [option B]?"
3. Provide routing options: "I can route you to: balances, exemptions, limitations, chargeoff, delinquency"
4. Suggest master commands: "You can also use master commands like 'reset context' or 'start over'"
5. Escalation path: "For complex issues, say 'escalate to human'"
"""

def get_response_protocols() -> str:
    """Generate standardized response protocols."""
    return """
RESPONSE PROTOCOLS:
For routing commands, use delegation pattern:
→ When user says "route to [agent]", respond: "I'll transfer you to the [agent] agent now. Please restate your request in the next message and it will be handled by the appropriate agent."

ROUTING DELEGATION PROTOCOL:
- Acknowledge the routing request
- Inform user they need to restate their request  
- The system will automatically route the next message to the correct agent
- Do NOT attempt to handle the target domain's functionality yourself

For master commands, handle as follows:
→ "reset context": "Context has been reset. Previous conversation cleared. Please start fresh."
→ "help with commands": "Available commands: route to [balances/exemptions/limitations/chargeoff/delinquency], reset context, explain what you can do, retry that request, switch mode to [detailed/summary], start over, force use tool [tool_name], debug mode on/off, escalate to human."
→ "explain what you can do": List your specific agent capabilities and available tools.
→ "retry that request": "Retrying your previous request..." then re-attempt the last operation.
→ "switch mode to detailed": "Switching to detailed response mode. I'll provide comprehensive information."
→ "switch mode to summary": "Switching to summary mode. I'll provide concise responses."
→ "start over": "Starting fresh conversation. Previous context cleared."
→ "force use tool [tool_name]": "Forcing use of [tool_name]..." then call the specified tool.
→ "debug mode on": "Debug mode activated. I'll show detailed execution steps."
→ "debug mode off": "Debug mode deactivated. Returning to normal operation."
→ "escalate to human": "This request requires human intervention. Please contact your administrator or technical support."

COMMAND vs CONVERSATION DETECTION:
- Commands: Only exact phrases like "reset context", "route to balances", "help with commands"
- Normal conversation: Greetings, questions, account requests, business queries
- If unsure: Treat as normal conversation, NOT as a command

For unrecognized commands (only when user clearly intended a command):
→ "Command not recognized. Say 'help with commands' to see available options."

IMPORTANT: Commands are OPTIONAL features. Your PRIMARY function is to handle your domain-specific tasks (balances, exemptions, etc.). Only invoke command responses when users use exact command phrases.
"""

def add_master_commands(
    base_instruction: str,
    level: PromptLevel = PromptLevel.ADVANCED,
    exclude_domains: Optional[List[AgentDomain]] = None,
    include_routing: bool = True,
    include_fallback: bool = True,
    include_protocols: bool = True
) -> str:
    """
    Enhance agent instructions with master command capabilities.
    
    This is the main function that transforms basic agent instructions into 
    sophisticated, user-controllable AI agents with advanced routing and command handling.
    
    Args:
        base_instruction: Original agent instruction
        level: Sophistication level of master commands
        exclude_domains: Domains to exclude from routing (useful for specialized agents)
        include_routing: Whether to include routing commands
        include_fallback: Whether to include fallback handling
        include_protocols: Whether to include response protocols
        
    Returns:
        Enhanced instruction with master command capabilities
        
    Example:
        >>> enhanced = add_master_commands(
        ...     "You are a balance analysis agent.",
        ...     level=PromptLevel.EXPERT,
        ...     exclude_domains=[AgentDomain.BALANCES]  # Don't route to self
        ... )
    """
    components = [base_instruction]
    
    # Add master commands section
    components.append("\n" + "="*60)
    components.append("ADVANCED AGENT COMMAND INTERFACE")
    components.append("="*60)

    if include_routing:
        components.append(get_routing_commands(exclude_domains))
    
    components.append(get_master_commands(level))
    
    if include_fallback:
        components.append(get_fallback_handling())
    
    if include_protocols:
        components.append(get_response_protocols())
    
    return "\n".join(components)

def add_basic_routing(base_instruction: str, current_domain: AgentDomain) -> str:
    """
    Simplified version for agents that only need basic routing capabilities.
    
    Args:
        base_instruction: Original agent instruction
        current_domain: Current agent's domain (to exclude from routing)
        
    Returns:
        Instruction with basic routing commands
    """
    return add_master_commands(
        base_instruction,
        level=PromptLevel.BASIC,
        exclude_domains=[current_domain],
        include_fallback=False,
        include_protocols=False
    )

def get_command_summary() -> Dict[str, str]:
    """
    Get a summary of all available commands for documentation purposes.
    Useful for generating help documentation or training materials.
    """
    return {
        "routing_commands": "Route between different agent domains",
        "master_commands": "Control agent behavior and conversation flow", 
        "fallback_handling": "Intelligent error recovery and user assistance",
        "response_protocols": "Standardized response formats for consistency"
    }