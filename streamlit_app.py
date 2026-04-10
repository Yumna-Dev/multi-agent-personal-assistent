"""
Streamlit UI for Personal Assistant Multi-Agent System
Interactive web interface for calendar, email, and contact management
"""

import streamlit as st
import os
from datetime import datetime
from dotenv import load_dotenv
from multi_agent_system import PersonalAssistantSystem
from google_auth import test_connection
import pandas as pd

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Personal Assistant AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff7f0e;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .warning-box {
        padding: 1rem;
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)


# Initialize session state
if 'assistant' not in st.session_state:
    st.session_state.assistant = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False


def initialize_assistant(enable_hitl):
    """Initialize the multi-agent system"""
    try:
        assistant = PersonalAssistantSystem(enable_human_in_loop=enable_hitl)
        st.session_state.assistant = assistant
        return True, "Assistant initialized successfully!"
    except Exception as e:
        return False, f"Error initializing assistant: {str(e)}"


def check_google_auth():
    """Check Google API authentication status"""
    try:
        result = test_connection()
        return result
    except Exception as e:
        return {
            'success': False,
            'message': f"Authentication check failed: {str(e)}"
        }


# ============================================================================
# Sidebar - Configuration
# ============================================================================

with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    
    # API Key check
    api_key_status = "✅ Set" if os.getenv("GOOGLE_API_KEY") else "❌ Not Set"
    st.info(f"**GOOGLE_API_KEY:** {api_key_status}")
    
    # Google Authentication
    st.markdown("---")
    st.markdown("### 🔐 Google Authentication")
    
    if st.button("Test Google Connection"):
        with st.spinner("Testing connection..."):
            result = check_google_auth()
            
            if result['success']:
                st.success(f"✅ Connected as: {result['email']}")
                st.session_state.authenticated = True
            else:
                st.error(f"❌ {result['message']}")
                st.info("Please ensure credentials.json is in the root directory and run authentication.")
    
    # Human-in-the-Loop toggle
    st.markdown("---")
    enable_hitl = st.checkbox(
        "Enable Human-in-the-Loop",
        value=False,
        help="Require approval before sending emails or creating calendar events"
    )
    
    # Initialize/Reinitialize assistant
    if st.button("Initialize Assistant"):
        with st.spinner("Initializing..."):
            success, message = initialize_assistant(enable_hitl)
            if success:
                st.success(message)
            else:
                st.error(message)
    
    # Contact Management
    st.markdown("---")
    st.markdown("### 📇 Quick Contact View")
    
    if st.button("View All Contacts"):
        try:
            df = pd.read_csv('contacts.csv')
            st.dataframe(df, use_container_width=True)
        except Exception as e:
            st.error(f"Error loading contacts: {str(e)}")
    
    # Clear chat history
    st.markdown("---")
    if st.button("Clear Chat History"):
        st.session_state.chat_history = []
        st.success("Chat history cleared!")


# ============================================================================
# Main Content
# ============================================================================

st.markdown('<p class="main-header">🤖 Personal Assistant AI</p>', unsafe_allow_html=True)

# Tab navigation
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat Assistant",
    "📅 Calendar",
    "📧 Email",
    "📇 Contacts"
])

# ============================================================================
# Tab 1: Chat Assistant
# ============================================================================

with tab1:
    st.markdown("### Chat with Your Personal Assistant")
    
    # Check if assistant is initialized
    if st.session_state.assistant is None:
        st.warning("⚠️ Please initialize the assistant from the sidebar first.")
    else:
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for i, (role, message) in enumerate(st.session_state.chat_history):
                if role == "user":
                    st.markdown(f"**You:** {message}")
                else:
                    st.markdown(f"**Assistant:** {message}")
                st.markdown("---")
        
        # Chat input
        col1, col2 = st.columns([5, 1])
        with col1:
            user_input = st.text_input(
                "Ask me anything:",
                key="chat_input",
                placeholder="e.g., Schedule a meeting with Alice tomorrow at 2pm"
            )
        with col2:
            send_button = st.button("Send", type="primary")
        
        # Quick action buttons
        st.markdown("**Quick Actions:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📅 View my calendar"):
                user_input = "Show me my upcoming events"
                send_button = True
        
        with col2:
            if st.button("📧 Check inbox"):
                user_input = "Give me a summary of my inbox"
                send_button = True
        
        with col3:
            if st.button("📇 List contacts"):
                user_input = "Show me all contacts"
                send_button = True
        
        # Process user input
        if send_button and user_input:
            # Add user message to history
            st.session_state.chat_history.append(("user", user_input))
            
            # Process request
            with st.spinner("Processing..."):
                try:
                    response = st.session_state.assistant.process_simple(user_input)
                    st.session_state.chat_history.append(("assistant", response))
                    st.rerun()
                except Exception as e:
                    error_msg = f"Error: {str(e)}"
                    st.session_state.chat_history.append(("assistant", error_msg))
                    st.error(error_msg)


# ============================================================================
# Tab 2: Calendar Management
# ============================================================================

with tab2:
    st.markdown("### Calendar Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Create Event")
        
        with st.form("create_event_form"):
            event_title = st.text_input("Event Title")
            event_date = st.date_input("Date")
            event_start_time = st.time_input("Start Time")
            event_duration = st.selectbox(
                "Duration (minutes)",
                [30, 60, 90, 120, 180]
            )
            event_attendees = st.text_area(
                "Attendees (one email per line)",
                placeholder="alice@example.com\nbob@example.com"
            )
            event_location = st.text_input("Location (optional)")
            event_description = st.text_area("Description (optional)")
            
            submit_event = st.form_submit_button("Create Event")
            
            if submit_event and event_title:
                # Calculate end time
                from datetime import datetime, timedelta
                start_dt = datetime.combine(event_date, event_start_time)
                end_dt = start_dt + timedelta(minutes=event_duration)
                
                # Parse attendees
                attendees = [email.strip() for email in event_attendees.split('\n') if email.strip()]
                
                # Create request
                request = f"""Schedule an event:
                Title: {event_title}
                Start: {start_dt.isoformat()}
                End: {end_dt.isoformat()}
                Attendees: {', '.join(attendees)}
                Location: {event_location}
                Description: {event_description}
                """
                
                if st.session_state.assistant:
                    with st.spinner("Creating event..."):
                        try:
                            response = st.session_state.assistant.process_simple(request)
                            st.success(response)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                else:
                    st.warning("Please initialize the assistant first.")
    
    with col2:
        st.markdown("#### Check Availability")
        
        with st.form("check_availability_form"):
            avail_date = st.date_input("Check Date")
            avail_duration = st.selectbox(
                "Meeting Duration (minutes)",
                [30, 60, 90, 120],
                key="avail_duration"
            )
            
            submit_avail = st.form_submit_button("Check Availability")
            
            if submit_avail:
                request = f"Check available time slots on {avail_date.isoformat()} for {avail_duration} minute meetings"
                
                if st.session_state.assistant:
                    with st.spinner("Checking availability..."):
                        try:
                            response = st.session_state.assistant.process_simple(request)
                            st.info(response)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                else:
                    st.warning("Please initialize the assistant first.")


# ============================================================================
# Tab 3: Email Management
# ============================================================================

with tab3:
    st.markdown("### Email Management")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Compose Email")
        
        with st.form("compose_email_form"):
            email_to = st.text_area(
                "To (one email per line)",
                placeholder="alice@example.com\nbob@example.com"
            )
            email_subject = st.text_input("Subject")
            email_body = st.text_area(
                "Message",
                height=200,
                placeholder="Type your message here..."
            )
            email_cc = st.text_input("CC (comma-separated, optional)")
            
            col_draft, col_send = st.columns(2)
            with col_draft:
                draft_button = st.form_submit_button("Save as Draft")
            with col_send:
                send_button = st.form_submit_button("Send Email", type="primary")
            
            if (draft_button or send_button) and email_to and email_subject:
                # Parse recipients
                to_list = [email.strip() for email in email_to.split('\n') if email.strip()]
                cc_list = [email.strip() for email in email_cc.split(',') if email.strip()] if email_cc else []
                
                if draft_button:
                    request = f"Create an email draft to {', '.join(to_list)} with subject '{email_subject}' and this message: {email_body}"
                else:
                    request = f"Send an email to {', '.join(to_list)} with subject '{email_subject}' and this message: {email_body}"
                
                if st.session_state.assistant:
                    with st.spinner("Processing..."):
                        try:
                            response = st.session_state.assistant.process_simple(request)
                            st.success(response)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                else:
                    st.warning("Please initialize the assistant first.")
    
    with col2:
        st.markdown("#### Quick Email Templates")
        
        if st.button("Meeting Reminder"):
            st.code("""Subject: Meeting Reminder

Hi team,

This is a friendly reminder about our upcoming meeting scheduled for [DATE] at [TIME].

Looking forward to seeing you there!

Best regards""", language=None)
        
        if st.button("Follow-up"):
            st.code("""Subject: Following Up

Hi [NAME],

I wanted to follow up on our previous conversation regarding [TOPIC].

Please let me know if you have any questions or need additional information.

Best regards""", language=None)
        
        if st.button("Thank You"):
            st.code("""Subject: Thank You

Hi [NAME],

Thank you for [REASON]. I really appreciate your help and support.

Looking forward to continuing our collaboration!

Best regards""", language=None)


# ============================================================================
# Tab 4: Contact Management
# ============================================================================

with tab4:
    st.markdown("### Contact Management")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Display contacts table
        try:
            df = pd.read_csv('contacts.csv')
            
            st.markdown("#### All Contacts")
            st.dataframe(df, use_container_width=True, height=400)
            
            # Search contacts
            st.markdown("#### Search Contacts")
            search_query = st.text_input("Search by name, email, or designation")
            
            if search_query:
                if st.session_state.assistant:
                    request = f"Search contacts for: {search_query}"
                    with st.spinner("Searching..."):
                        try:
                            response = st.session_state.assistant.process_simple(request)
                            st.info(response)
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
        
        except FileNotFoundError:
            st.warning("No contacts database found. Add contacts to get started!")
        except Exception as e:
            st.error(f"Error loading contacts: {str(e)}")
    
    with col2:
        st.markdown("#### Add New Contact")
        
        with st.form("add_contact_form"):
            new_name = st.text_input("Full Name")
            new_email = st.text_input("Email Address")
            new_designation = st.text_input("Designation/Title")
            
            submit_contact = st.form_submit_button("Add Contact", type="primary")
            
            if submit_contact and new_name and new_email and new_designation:
                request = f"Add a new contact: {new_name}, email {new_email}, designation {new_designation}"
                
                if st.session_state.assistant:
                    with st.spinner("Adding contact..."):
                        try:
                            response = st.session_state.assistant.process_simple(request)
                            st.success(response)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                else:
                    st.warning("Please initialize the assistant first.")


# ============================================================================
# Footer
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>Personal Assistant AI - Multi-Agent System with Supervisor Pattern</p>
    <p>Powered by LangChain, Claude, Google Calendar & Gmail APIs</p>
</div>
""", unsafe_allow_html=True)
