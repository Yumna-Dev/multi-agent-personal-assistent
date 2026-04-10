"""
Example Usage Script
Demonstrates different ways to interact with the Personal Assistant system
"""

from multi_agent_system import PersonalAssistantSystem
from langgraph.types import Command


def example_1_simple_calendar():
    """Example 1: Simple calendar scheduling"""
    print("=" * 80)
    print("Example 1: Simple Calendar Request")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Schedule a team standup tomorrow at 9am for 30 minutes"
    )
    
    print(response)
    print("\n")


def example_2_multi_domain():
    """Example 2: Multi-domain request (calendar + email)"""
    print("=" * 80)
    print("Example 2: Multi-Domain Request")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Schedule a design review meeting next Tuesday at 2pm for 1 hour with "
        "Alice Johnson, and send her an email reminder about preparing the mockups"
    )
    
    print(response)
    print("\n")


def example_3_contact_search_and_email():
    """Example 3: Search contacts and send email"""
    print("=" * 80)
    print("Example 3: Contact Search + Email")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Find all engineers in our contacts and send them a reminder "
        "about the code review session this Friday"
    )
    
    print(response)
    print("\n")


def example_4_availability_check():
    """Example 4: Check availability and schedule"""
    print("=" * 80)
    print("Example 4: Availability Check + Scheduling")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Find available 1-hour slots tomorrow afternoon, then schedule "
        "a meeting with Bob Smith at the first available time"
    )
    
    print(response)
    print("\n")


def example_5_email_draft():
    """Example 5: Create email draft instead of sending"""
    print("=" * 80)
    print("Example 5: Create Email Draft")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Create a draft email to the marketing team about the new product launch. "
        "Keep it professional but friendly."
    )
    
    print(response)
    print("\n")


def example_6_contact_management():
    """Example 6: Contact database operations"""
    print("=" * 80)
    print("Example 6: Contact Management")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    # Add a new contact
    response = assistant.process_simple(
        "Add a new contact: Sarah Williams, sarah@example.com, UX Designer"
    )
    print("Add contact:", response)
    print()
    
    # Search for the contact
    response = assistant.process_simple(
        "Find Sarah in our contacts"
    )
    print("Search result:", response)
    print("\n")


def example_7_human_in_the_loop():
    """Example 7: Human-in-the-loop workflow"""
    print("=" * 80)
    print("Example 7: Human-in-the-Loop (Email Approval)")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=True)
    
    config = {"configurable": {"thread_id": "example7"}}
    
    # Start request that will trigger interrupt
    query = "Send Alice an email about the upcoming project deadline"
    
    print(f"Request: {query}\n")
    
    interrupts = []
    for step in assistant.process_request(query, config):
        for update in step.values():
            if isinstance(update, dict):
                for message in update.get("messages", []):
                    print(f"[{message.type}]: {message.content}")
            else:
                # Interrupt occurred
                interrupt_ = update[0]
                interrupts.append(interrupt_)
                print(f"\n🛑 INTERRUPTED: {interrupt_.id}")
                
                for request in interrupt_.value["action_requests"]:
                    print(f"\n{request['description']}")
                    print(f"Tool: {request['action']['tool']}")
                    print(f"Args: {request['action']['args']}")
    
    if interrupts:
        print("\n" + "=" * 80)
        print("User Decision Options:")
        print("1. Approve - Send as-is")
        print("2. Edit - Modify before sending")
        print("3. Reject - Don't send")
        print("=" * 80)
        
        # For demo, we'll approve
        print("\nDemo: Approving the email...\n")
        
        resume = {}
        for interrupt_ in interrupts:
            resume[interrupt_.id] = {"decisions": [{"type": "approve"}]}
        
        for step in assistant.process_request(Command(resume=resume), config):
            for update in step.values():
                if isinstance(update, dict):
                    for message in update.get("messages", []):
                        print(f"[{message.type}]: {message.content}")
    
    print("\n")


def example_8_complex_workflow():
    """Example 8: Complex multi-step workflow"""
    print("=" * 80)
    print("Example 8: Complex Workflow")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Find all product managers in our contacts, check my calendar for "
        "available time next week for a 2-hour meeting, schedule the meeting "
        "at the first available slot, and send all attendees an email with "
        "the agenda: Q1 planning, budget review, and team allocations"
    )
    
    print(response)
    print("\n")


def example_9_inbox_check():
    """Example 9: Check inbox and respond"""
    print("=" * 80)
    print("Example 9: Inbox Management")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Give me a summary of my inbox, and show me any unread messages "
        "from the last 24 hours"
    )
    
    print(response)
    print("\n")


def example_10_calendar_overview():
    """Example 10: Get calendar overview"""
    print("=" * 80)
    print("Example 10: Calendar Overview")
    print("=" * 80)
    
    assistant = PersonalAssistantSystem(enable_human_in_loop=False)
    
    response = assistant.process_simple(
        "Show me all my meetings for the next 7 days and let me know "
        "if there are any scheduling conflicts"
    )
    
    print(response)
    print("\n")


def run_all_examples():
    """Run all examples in sequence"""
    examples = [
        ("Simple Calendar", example_1_simple_calendar),
        ("Multi-Domain Request", example_2_multi_domain),
        ("Contact Search + Email", example_3_contact_search_and_email),
        ("Availability Check", example_4_availability_check),
        ("Email Draft", example_5_email_draft),
        ("Contact Management", example_6_contact_management),
        ("Human-in-the-Loop", example_7_human_in_the_loop),
        ("Complex Workflow", example_8_complex_workflow),
        ("Inbox Management", example_9_inbox_check),
        ("Calendar Overview", example_10_calendar_overview),
    ]
    
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "PERSONAL ASSISTANT EXAMPLES" + " " * 31 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")
    
    for i, (name, func) in enumerate(examples, 1):
        print(f"\n>>> Running Example {i}: {name}\n")
        try:
            func()
        except Exception as e:
            print(f"❌ Error in {name}: {str(e)}\n")
        
        input("Press Enter to continue to next example...")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Run specific example
        example_num = int(sys.argv[1])
        examples = [
            example_1_simple_calendar,
            example_2_multi_domain,
            example_3_contact_search_and_email,
            example_4_availability_check,
            example_5_email_draft,
            example_6_contact_management,
            example_7_human_in_the_loop,
            example_8_complex_workflow,
            example_9_inbox_check,
            example_10_calendar_overview,
        ]
        
        if 1 <= example_num <= len(examples):
            examples[example_num - 1]()
        else:
            print(f"Invalid example number. Choose 1-{len(examples)}")
    else:
        # Run all examples
        run_all_examples()
