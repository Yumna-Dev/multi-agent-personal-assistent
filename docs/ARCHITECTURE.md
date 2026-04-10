# Technical Architecture Documentation

## System Overview

The Personal Assistant AI is a multi-agent system built using the **Supervisor Pattern**, where a central supervisor agent coordinates three specialized sub-agents to handle calendar, email, and contact management operations.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │  Streamlit   │  │  Python API  │  │  CLI (Optional)    │   │
│  │  Web UI      │  │  Interface   │  │  Interface         │   │
│  └──────┬───────┘  └──────┬───────┘  └─────────┬──────────┘   │
└─────────┼──────────────────┼──────────────────────┼──────────────┘
          │                  │                      │
          └──────────────────┼──────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SUPERVISOR AGENT LAYER                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  Supervisor Agent (Claude Sonnet 4.5)                  │    │
│  │  - Analyzes user requests                              │    │
│  │  - Routes to appropriate sub-agents                    │    │
│  │  - Coordinates multi-domain workflows                  │    │
│  │  - Synthesizes responses                               │    │
│  └─────────┬──────────────┬──────────────┬─────────────────┘   │
│            │              │              │                      │
└────────────┼──────────────┼──────────────┼──────────────────────┘
             │              │              │
   ┌─────────▼─────┐  ┌────▼──────┐  ┌───▼──────────┐
   │               │  │           │  │              │
┌──┴─────────────┐ │ ┌┴───────────┐│ ┌┴──────────────┐
│  Calendar      │ │ │  Email     ││ │  Data         │
│  Sub-Agent     │ │ │  Sub-Agent ││ │  Sub-Agent    │
│  (Claude 4.5)  │ │ │  (Claude)  ││ │  (Claude)     │
└────┬───────────┘ │ └┬───────────┘│ └┬──────────────┘
     │             │  │            │  │
     │  Tools:     │  │  Tools:    │  │  Tools:
     │  ├─create   │  │  ├─send    │  │  ├─search
     │  ├─check    │  │  ├─draft   │  │  ├─add
     │  ├─list     │  │  ├─search  │  │  ├─update
     │  └─cancel   │  │  └─compose │  │  └─delete
     │             │  │            │  │
     └─────┬───────┘  └────┬───────┘  └────┬─────────
           │               │               │
┌──────────▼───────┐  ┌────▼──────┐  ┌────▼──────────┐
│  Google Calendar │  │  Gmail    │  │  Local CSV    │
│  API             │  │  API      │  │  Database     │
└──────────────────┘  └───────────┘  └───────────────┘
```

## Component Details

### 1. Supervisor Agent

**Purpose**: Central coordinator for all operations

**Responsibilities**:
- Parse and understand user requests
- Determine which sub-agents to invoke
- Coordinate multi-step workflows
- Synthesize results from multiple agents
- Maintain conversation context

**Implementation**:
```python
File: multi_agent_system.py
Class: PersonalAssistantSystem
Agent: supervisor (created by create_supervisor())

Tools available to supervisor:
- schedule_event (wraps calendar agent)
- manage_email (wraps email agent)
- manage_contacts (wraps data agent)
```

**Decision Logic**:
```
User Request → Analyze Intent → Determine Domains
    ↓
Single Domain:
    → Call appropriate sub-agent
    → Return result

Multiple Domains:
    → Call sub-agents in sequence
    → Coordinate dependencies
    → Synthesize unified response
```

### 2. Calendar Sub-Agent

**Purpose**: Handle all calendar-related operations

**Capabilities**:
- Natural language date/time parsing
- Event creation and management
- Availability checking
- Calendar invitations
- Event listing and cancellation

**Tools**:
1. `create_calendar_event()`
   - Creates events in Google Calendar
   - Sends invitations to attendees
   - Parameters: title, start_time, end_time, attendees, location, description

2. `get_available_time_slots()`
   - Checks calendar availability
   - Considers existing events
   - Parameters: date, duration_minutes, attendees

3. `list_upcoming_events()`
   - Lists future events
   - Parameters: days_ahead

4. `cancel_event()`
   - Cancels existing events
   - Parameters: event_id

**Implementation**:
```python
File: calendar_tools.py
Integration: Google Calendar API v3
Authentication: OAuth 2.0
```

### 3. Email Sub-Agent

**Purpose**: Manage email communications

**Capabilities**:
- Professional email composition
- Email sending via Gmail
- Draft creation for review
- Email search and retrieval
- Inbox management

**Tools**:
1. `send_email()`
   - Sends emails via Gmail API
   - Parameters: to, subject, body, cc, html

2. `draft_email()`
   - Creates drafts for review
   - Parameters: to, subject, body, cc

3. `search_emails()`
   - Searches inbox
   - Parameters: query, max_results

4. `get_inbox_summary()`
   - Summarizes recent emails
   - Parameters: max_results

5. `compose_professional_email()`
   - AI-assisted composition
   - Parameters: recipient_info, purpose, tone

**Implementation**:
```python
File: email_tools.py
Integration: Gmail API v1
Authentication: OAuth 2.0
```

### 4. Data Sub-Agent

**Purpose**: Manage contact database

**Capabilities**:
- Contact search and retrieval
- Add/update/delete operations
- CSV-based persistence
- Email address resolution

**Tools**:
1. `search_contacts()`
   - Search by name, email, or designation
   - Parameters: query

2. `get_all_contacts()`
   - List all contacts
   - No parameters

3. `add_contact()`
   - Add new contact
   - Parameters: email, name, designation

4. `update_contact()`
   - Update existing contact
   - Parameters: email, name, designation

5. `delete_contact()`
   - Remove contact
   - Parameters: email

**Implementation**:
```python
File: data_tools.py
Storage: Local CSV file (contacts.csv)
Format: email,name,designation
```

## Data Flow

### Simple Request Flow

```
User: "Schedule a meeting tomorrow at 2pm"
  ↓
[Supervisor receives request]
  ↓
[Supervisor calls schedule_event tool]
  ↓
[Calendar agent processes request]
  ↓
[Calendar agent calls create_calendar_event]
  ↓
[Google Calendar API creates event]
  ↓
[Calendar agent returns confirmation]
  ↓
[Supervisor returns final response to user]
```

### Complex Multi-Domain Flow

```
User: "Schedule a meeting with Alice and send her a reminder"
  ↓
[Supervisor analyzes: needs calendar + email]
  ↓
[Step 1: Supervisor calls manage_contacts]
  ↓
[Data agent finds Alice's email]
  ↓
[Step 2: Supervisor calls schedule_event]
  ↓
[Calendar agent creates event with Alice]
  ↓
[Step 3: Supervisor calls manage_email]
  ↓
[Email agent sends reminder to Alice]
  ↓
[Supervisor synthesizes all results]
  ↓
[Returns unified response to user]
```

## Human-in-the-Loop Architecture

```
Request → Agent → Tool Call → [INTERRUPT]
                                   ↓
                          ┌────────┴────────┐
                          │ User Review     │
                          │ - Approve       │
                          │ - Edit          │
                          │ - Reject        │
                          └────────┬────────┘
                                   ↓
                          Resume Execution
```

**Implementation**:
- Uses LangChain's `HumanInTheLoopMiddleware`
- Configured on sub-agents for specific tools
- Requires checkpointer for state persistence
- Supports approve/edit/reject decisions

**Configuration**:
```python
# Calendar agent with HITL
middleware=[
    HumanInTheLoopMiddleware(
        interrupt_on={"create_calendar_event": True},
        description_prefix="📅 Calendar event pending approval",
    )
]

# Email agent with HITL
middleware=[
    HumanInTheLoopMiddleware(
        interrupt_on={"send_email": True},
        description_prefix="📧 Outbound email pending approval",
    )
]
```

## Technology Stack

### Core Framework
- **LangChain**: Agent framework and tool orchestration
- **LangGraph**: Agent state management and workflows
- **Anthropic Claude**: Large language model (Sonnet 4.5)

### Integrations
- **Google Calendar API v3**: Calendar operations
- **Gmail API v1**: Email operations
- **pandas**: Contact data management

### User Interface
- **Streamlit**: Web-based UI
- **Python**: CLI and API access

### Authentication
- **OAuth 2.0**: Google API authentication
- **google-auth**: Python OAuth library

### Storage
- **CSV**: Local contact database
- **pickle**: Cached credentials

## API Rate Limits

### Google Calendar API
- 1,000,000 queries per day
- 60 queries per minute per user

### Gmail API
- 1,000,000,000 quota units per day
- Send: 100 units per message

### Anthropic API
- Varies by plan
- Implement retry logic for rate limits

## Security Architecture

### Credential Management
```
Environment Variables (.env)
  ├─ ANTHROPIC_API_KEY
  └─ LANGSMITH_API_KEY (optional)

OAuth Credentials (credentials.json)
  ├─ client_id
  ├─ client_secret
  └─ redirect_uri

Token Storage (token.pickle)
  ├─ access_token
  ├─ refresh_token
  └─ expiry
```

### Security Best Practices
1. Never commit credentials to version control
2. Use environment variables for API keys
3. Implement HITL for sensitive operations
4. Regular token refresh
5. Encrypt stored tokens in production

## Error Handling

### Error Types and Handling

1. **Authentication Errors**
   ```python
   try:
       service = get_calendar_service()
   except FileNotFoundError:
       # credentials.json missing
   except RefreshError:
       # token expired, re-authenticate
   ```

2. **API Errors**
   ```python
   try:
       event = create_calendar_event(...)
   except HttpError as e:
       # Handle API-specific errors
       # Log and return user-friendly message
   ```

3. **Agent Errors**
   ```python
   try:
       response = agent.invoke(...)
   except Exception as e:
       # Agent execution failed
       # Graceful degradation
   ```

## Performance Considerations

### Optimization Strategies

1. **Caching**
   - Cache contact lookups
   - Cache calendar availability checks
   - Use LangChain's caching for LLM calls

2. **Batching**
   - Batch calendar event creation
   - Batch email sending when possible

3. **Async Operations**
   - Use async for independent operations
   - Parallel sub-agent calls when possible

4. **Connection Pooling**
   - Reuse Google API service objects
   - Maintain persistent connections

## Monitoring and Debugging

### LangSmith Integration

```python
# Enable tracing
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_API_KEY"] = "your-key"

# View at: https://smith.langchain.com/
```

**Traces Include**:
- Agent decisions and reasoning
- Tool calls and responses
- Timing information
- Error logs

### Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('assistant.log'),
        logging.StreamHandler()
    ]
)
```

## Scalability

### Horizontal Scaling
- Deploy multiple instances
- Load balancer for web UI
- Shared contact database (upgrade from CSV)

### Vertical Scaling
- Increase agent concurrency
- Optimize LLM calls
- Cache frequently used data

### Database Migration Path
```
CSV → SQLite → PostgreSQL → Cloud Database
(current) (100s users) (1000s users) (10000s users)
```

## Extension Points

### Adding New Sub-Agents

1. Create tool file (e.g., `slack_tools.py`)
2. Implement tools with `@tool` decorator
3. Create agent with tools
4. Wrap agent as supervisor tool
5. Update supervisor prompt

### Adding New Integrations

```python
# Example: Slack integration
@tool
def send_slack_message(channel: str, message: str) -> str:
    # Implementation
    pass

slack_agent = create_agent(
    model,
    tools=[send_slack_message],
    system_prompt=SLACK_AGENT_PROMPT
)

@tool
def manage_slack(request: str) -> str:
    result = slack_agent.invoke(...)
    return result
```

### Custom UI Development

- Replace Streamlit with React/Next.js
- Build mobile app (React Native, Flutter)
- Create Chrome extension
- Develop voice interface

## Testing Strategy

### Unit Tests
```python
# Test individual tools
def test_create_calendar_event():
    result = create_calendar_event(...)
    assert "Event created" in result

# Test agent responses
def test_calendar_agent():
    result = calendar_agent.invoke(...)
    assert result is not None
```

### Integration Tests
```python
# Test end-to-end workflows
def test_schedule_and_email():
    assistant = PersonalAssistantSystem()
    result = assistant.process_simple(
        "Schedule meeting and send email"
    )
    assert "Event created" in result
    assert "Email sent" in result
```

### Mock Testing
```python
from unittest.mock import patch

@patch('calendar_tools.get_calendar_service')
def test_with_mock(mock_service):
    # Test without real API calls
    pass
```

## Deployment Architectures

### Local Deployment
```
User Machine
  └─ Python Process
     └─ Streamlit Server (localhost:8501)
```

### Cloud Deployment
```
Cloud Platform (AWS/GCP/Azure)
  ├─ Application Server
  │  └─ Docker Container
  │     └─ Streamlit App
  ├─ Database (for contacts)
  └─ Secrets Manager (for credentials)
```

### Multi-User Deployment
```
Load Balancer
  ├─ App Server 1
  ├─ App Server 2
  └─ App Server N
       ↓
  Shared Database
       ↓
  Redis Cache
```

## Cost Analysis

### API Costs (Monthly Estimates)

**Anthropic Claude**
- Pro Plan: $20/month (includes significant usage)
- API Usage: ~$0.003 per 1K input tokens
- Estimate: $20-50/month for personal use

**Google APIs**
- Free tier: Sufficient for personal use
- Calendar API: Free up to 1M queries/day
- Gmail API: Free up to 1B quota units/day

**Total Estimated Cost**: $20-50/month for personal use

### Infrastructure Costs

**Local Deployment**: $0

**Cloud Deployment** (Small):
- VM Instance: $10-20/month
- Database: $10/month
- Total: ~$30/month

## Compliance and Privacy

### Data Handling
- Contact data stored locally
- No data sent to third parties (except Google/Anthropic)
- User controls all data

### GDPR Considerations
- Right to delete (delete_contact tool)
- Data portability (export CSV)
- Minimal data collection

### OAuth Scopes
- Request only necessary permissions
- Regular permission audits
- User can revoke at any time

---

**Architecture Version**: 1.0  
**Last Updated**: February 2026  
**Maintainer**: Personal Assistant AI Team
