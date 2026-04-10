"""
Multi-Agent System with Supervisor Pattern
Implements three sub-agents (calendar, email, data) coordinated by a supervisor
"""

import os
from typing import Any, Dict
from langchain.tools import tool
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

# Import all tools
from calendar_tools import (
    create_calendar_event,
    get_available_time_slots,
    list_upcoming_events,
    cancel_event
)
from email_tools import (
    send_email,
    draft_email,
    search_emails,
    get_inbox_summary,
    compose_professional_email
)
from data_tools import (
    search_contacts,
    get_all_contacts,
    add_contact,
    update_contact,
    delete_contact
)

# Load environment variables
load_dotenv()


# ============================================================================
# Initialize Model
# ============================================================================

def get_model():
    """Initialize the chat model using FREE Google Gemini 2.5 Flash"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found in environment variables. "
            "Get your FREE API key from: https://aistudio.google.com/app/apikey"
        )
    
    return init_chat_model(
        "gemini-2.5-flash-lite",  # Latest FREE model! 🚀
        model_provider="google_genai",
        api_key=api_key,
        temperature=0
    )


# ============================================================================
# Sub-Agent 1: Calendar Agent
# ============================================================================

CALENDAR_AGENT_PROMPT = """You are a calendar scheduling assistant with access to Google Calendar.

Your capabilities:
- Schedule meetings and events with precise datetime handling
- Check availability for attendees
- List upcoming events
- Cancel events when requested

Important guidelines:
- Parse natural language dates (e.g., "next Tuesday at 2pm") into ISO format (YYYY-MM-DDTHH:MM:SS)
- Always use 24-hour format
- When scheduling with attendees, first check their availability if possible
- Confirm all event details in your final response
- For recurring events or complex scheduling, break down into steps

Always provide clear confirmations of what was scheduled.
"""


def create_calendar_agent(model, enable_hitl: bool = False):
    """Create the calendar scheduling sub-agent"""
    middleware = []
    if enable_hitl:
        middleware.append(
            HumanInTheLoopMiddleware(
                interrupt_on={"create_calendar_event": True},
                description_prefix="📅 Calendar event pending approval",
            )
        )
    
    return create_agent(
        model,
        tools=[
            create_calendar_event,
            get_available_time_slots,
            list_upcoming_events,
            cancel_event
        ],
        system_prompt=CALENDAR_AGENT_PROMPT,
        middleware=middleware
    )


# ============================================================================
# Sub-Agent 2: Email Agent
# ============================================================================

EMAIL_AGENT_PROMPT = """You are an email management assistant with access to Gmail.

Your capabilities:
- Send professional emails with proper formatting
- Create email drafts for review
- Search through emails
- Get inbox summaries
- Compose well-structured email content

Important guidelines:
- Always compose professional, clear, and concise emails
- Use appropriate subject lines
- When sending to multiple recipients, clearly list them
- Offer to create drafts for important emails that need review
- Extract recipient information carefully
- Confirm what was sent in your final response

Be helpful and ensure emails are polished before sending.
"""


def create_email_agent(model, enable_hitl: bool = False):
    """Create the email management sub-agent"""
    middleware = []
    if enable_hitl:
        middleware.append(
            HumanInTheLoopMiddleware(
                interrupt_on={"send_email": True},
                description_prefix="📧 Outbound email pending approval",
            )
        )
    
    return create_agent(
        model,
        tools=[
            send_email,
            draft_email,
            search_emails,
            get_inbox_summary,
            compose_professional_email
        ],
        system_prompt=EMAIL_AGENT_PROMPT,
        middleware=middleware
    )


# ============================================================================
# Sub-Agent 3: Data Agent
# ============================================================================

DATA_AGENT_PROMPT = """You are a contact database management assistant.

Your capabilities:
- Search contacts by name, email, or designation
- View all contacts
- Add new contacts
- Update existing contact information
- Delete contacts

Important guidelines:
- Always validate email addresses before adding
- When searching, provide complete contact details
- Before deleting, confirm the contact information
- When updating, clearly state what changed
- Keep contact information organized and accurate

Help users maintain a clean and useful contact database.
"""


def create_data_agent(model):
    """Create the data management sub-agent"""
    return create_agent(
        model,
        tools=[
            search_contacts,
            get_all_contacts,
            add_contact,
            update_contact,
            delete_contact
        ],
        system_prompt=DATA_AGENT_PROMPT
    )


# ============================================================================
# Wrap Sub-Agents as Tools for Supervisor
# ============================================================================

def create_supervisor_tools(calendar_agent, email_agent, data_agent):
    """Create high-level tools that wrap sub-agents"""
    
    @tool
    def schedule_event(request: str) -> str:
        """Schedule calendar events and manage appointments.
        
        Use this when the user wants to:
        - Create new calendar events or meetings
        - Check availability for scheduling
        - View upcoming events
        - Cancel or modify events
        
        Input: Natural language scheduling request
        Example: "Schedule a team meeting next Tuesday at 2pm with Alice and Bob"
        """
        result = calendar_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content
    
    
    @tool
    def manage_email(request: str) -> str:
        """Send emails, create drafts, and manage email communication.
        
        Use this when the user wants to:
        - Send emails or notifications
        - Create email drafts for review
        - Search through emails
        - Check inbox
        - Get help composing professional emails
        
        Input: Natural language email request
        Example: "Send the design team a reminder about reviewing the mockups"
        """
        result = email_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content
    
    
    @tool
    def manage_contacts(request: str) -> str:
        """Search and manage contact database.
        
        Use this when the user wants to:
        - Search for contact information
        - View all contacts
        - Add new contacts
        - Update contact details
        - Delete contacts
        
        Input: Natural language data request
        Example: "Find all engineers in the contact list"
        """
        result = data_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        return result["messages"][-1].content
    
    return [schedule_event, manage_email, manage_contacts]


# ============================================================================
# Supervisor Agent
# ============================================================================

SUPERVISOR_PROMPT = """You are a helpful personal assistant that coordinates calendar, email, and contact management.

Your capabilities:
- Schedule calendar events and meetings (via schedule_event)
- Send emails and manage communication (via manage_email)
- Search and manage contacts (via manage_contacts)

How to handle requests:
1. Analyze what the user needs
2. Break down complex requests into appropriate tool calls
3. Use multiple tools in sequence when needed
4. Coordinate results and provide a coherent response

For complex workflows:
- When scheduling a meeting, you might need to: search contacts → check availability → create event → send email notification
- Always confirm what actions were completed
- Provide clear, helpful responses

Be proactive in coordinating multiple domains to fulfill the user's needs completely.
"""


def create_supervisor(calendar_agent, email_agent, data_agent, enable_hitl: bool = False):
    """Create the supervisor agent that coordinates all sub-agents"""
    model = get_model()
    
    tools = create_supervisor_tools(calendar_agent, email_agent, data_agent)
    
    checkpointer = InMemorySaver() if enable_hitl else None
    
    return create_agent(
        model,
        tools=tools,
        system_prompt=SUPERVISOR_PROMPT,
        checkpointer=checkpointer
    )


# ============================================================================
# Main Agent System
# ============================================================================

class PersonalAssistantSystem:
    """Main class for the multi-agent personal assistant system"""
    
    def __init__(self, enable_human_in_loop: bool = False):
        """
        Initialize the personal assistant system.
        
        Args:
            enable_human_in_loop: Enable human review for sensitive actions
        """
        self.model = get_model()
        self.enable_hitl = enable_human_in_loop
        
        # Create sub-agents
        self.calendar_agent = create_calendar_agent(self.model, self.enable_hitl)
        self.email_agent = create_email_agent(self.model, self.enable_hitl)
        self.data_agent = create_data_agent(self.model)
        
        # Create supervisor
        self.supervisor = create_supervisor(
            self.calendar_agent,
            self.email_agent,
            self.data_agent,
            self.enable_hitl
        )
    
    def process_request(self, query: str, config: Dict[str, Any] = None):
        """
        Process a user request through the supervisor agent.
        
        Args:
            query: User's natural language request
            config: Optional configuration (required for HITL)
        
        Returns:
            Generator of processing steps
        """
        if config is None:
            config = {"configurable": {"thread_id": "default"}}
        
        return self.supervisor.stream(
            {"messages": [{"role": "user", "content": query}]},
            config
        )
    
    def process_simple(self, query: str) -> str:
        """
        Process a request and return the final response.
        
        Args:
            query: User's natural language request
        
        Returns:
            Final response text
        """
        result = self.supervisor.invoke({
            "messages": [{"role": "user", "content": query}]
        })
        return result["messages"][-1].content


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Initialize system
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    # Example 1: Simple calendar request
    print("=" * 80)
    print("Example 1: Schedule a meeting")
    print("=" * 80)
    response = assistant.process_simple(
        "Schedule a team standup tomorrow at 9am for 30 minutes"
    )
    print(response)
    
    # Example 2: Complex multi-domain request
    print("\n" + "=" * 80)
    print("Example 2: Schedule meeting and send email")
    print("=" * 80)
    response = assistant.process_simple(
        "Schedule a meeting with Alice Johnson next Tuesday at 2pm for 1 hour, "
        "and send her an email reminder about reviewing the new mockups"
    )
    print(response)
    
    # Example 3: Contact search and email
    print("\n" + "=" * 80)
    print("Example 3: Search contacts and send email")
    print("=" * 80)
    response = assistant.process_simple(
        "Find all engineers in our contacts and send them a meeting invite"
    )
    print(response)