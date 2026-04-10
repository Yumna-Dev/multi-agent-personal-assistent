# Deployment Guide - Personal Assistant AI

## Complete Setup Instructions

### Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.9+ installed
- [ ] pip package manager
- [ ] Google account (for Calendar & Gmail)
- [ ] Anthropic account (for Claude API)
- [ ] Git (optional, for version control)

## Part 1: Google Cloud Setup (15 minutes)

### Step 1: Create Google Cloud Project

1. Navigate to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: "Personal Assistant AI"
4. Click "Create"

### Step 2: Enable Required APIs

1. In the Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Google Calendar API"
   - Click on it
   - Click "Enable"
3. Search for "Gmail API"
   - Click on it
   - Click "Enable"

### Step 3: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: "Personal Assistant AI"
   - User support email: your email
   - Developer contact: your email
   - Save and continue through scopes (no changes needed)
   - Add test users: your email
   - Save

4. Create OAuth Client ID:
   - Application type: "Desktop app"
   - Name: "Personal Assistant Desktop"
   - Click "Create"

5. Download credentials:
   - Click the download icon next to your OAuth client
   - Save as `credentials.json`

### Step 4: Verify Setup

Your `credentials.json` should look like:

```json
{
  "installed": {
    "client_id": "...",
    "project_id": "...",
    "auth_uri": "...",
    "token_uri": "...",
    ...
  }
}
```

## Part 2: Anthropic API Setup (5 minutes)

### Step 1: Get API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to "API Keys"
4. Click "Create Key"
5. Copy the key (starts with `sk-ant-`)

### Step 2: Save API Key

Keep this key secure - you'll need it for the `.env` file.

## Part 3: Project Installation (10 minutes)

### Step 1: Download Project Files

```bash
# If using git
git clone <repository-url>
cd personal-assistant-ai

# Or extract from zip
unzip personal-assistant-ai.zip
cd personal-assistant-ai
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- LangChain and LangGraph
- Anthropic SDK
- Google API libraries
- Streamlit
- pandas and other utilities

### Step 4: Configure Environment

```bash
# Create .env file
cp .env.template .env

# Edit .env file
# Add your Anthropic API key
nano .env  # or use any text editor
```

Your `.env` should contain:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Step 5: Add Google Credentials

```bash
# Place credentials.json in project root
# The file should be in the same directory as the Python files
cp /path/to/downloaded/credentials.json .
```

### Step 6: Verify Installation

```bash
# Check all files are present
ls -la

# You should see:
# - credentials.json
# - .env
# - requirements.txt
# - All .py files
# - contacts.csv
```

## Part 4: First-Time Authentication (5 minutes)

### Step 1: Run Authentication Script

```bash
python google_auth.py
```

### Step 2: Grant Permissions

1. Browser window will open automatically
2. Select your Google account
3. Click "Continue" through any warnings (app not verified)
4. Review permissions:
   - See, edit, share, and permanently delete all calendars
   - Send email on your behalf
5. Click "Continue"

### Step 3: Verify Success

You should see:

```python
{
    'success': True,
    'calendar': True,
    'gmail': True,
    'email': 'your@email.com',
    'message': 'Successfully connected to Google APIs'
}
```

A `token.pickle` file will be created - this stores your credentials.

## Part 5: Launch Application (2 minutes)

### Option 1: Streamlit UI (Recommended)

```bash
streamlit run streamlit_app.py
```

- Browser will open automatically at `http://localhost:8501`
- If not, navigate to the URL manually

### Option 2: Python API

```bash
python examples.py
```

Or create your own script:

```python
from multi_agent_system import PersonalAssistantSystem

assistant = PersonalAssistantSystem()
response = assistant.process_simple("Show me my calendar")
print(response)
```

## Testing Your Setup

### Test 1: Calendar Access

In Streamlit UI or Python:

```
Show me my upcoming events
```

Expected: List of your Google Calendar events

### Test 2: Email Access

```
Give me a summary of my inbox
```

Expected: Summary of recent emails

### Test 3: Contact Management

```
Find all contacts
```

Expected: List of contacts from contacts.csv

### Test 4: Multi-Domain Operation

```
Schedule a test meeting tomorrow at 2pm and send me a confirmation email
```

Expected: Calendar event created + email sent

## Common Issues and Solutions

### Issue 1: "credentials.json not found"

**Solution:**
```bash
# Verify file exists
ls -la credentials.json

# Check it's in the correct directory
pwd
# Should show the project root directory
```

### Issue 2: "Invalid API key"

**Solution:**
```bash
# Verify .env file
cat .env
# Should show: ANTHROPIC_API_KEY=sk-ant-...

# Check for extra spaces or quotes
# File should have NO quotes around the key
```

### Issue 3: "Token expired"

**Solution:**
```bash
# Delete token and re-authenticate
rm token.pickle
python google_auth.py
```

### Issue 4: "App not verified" warning

**Solution:**
- Click "Advanced"
- Click "Go to Personal Assistant AI (unsafe)"
- This is normal for development apps
- For production, submit app for verification

### Issue 5: "Package not found" errors

**Solution:**
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall --no-cache-dir
```

### Issue 6: Streamlit won't start

**Solution:**
```bash
# Check if port is in use
# Kill any existing Streamlit processes
pkill -f streamlit

# Try different port
streamlit run streamlit_app.py --server.port 8502
```

## Security Best Practices

### 1. Protect Your Credentials

```bash
# Never commit these files
echo "credentials.json" >> .gitignore
echo "token.pickle" >> .gitignore
echo ".env" >> .gitignore
```

### 2. Use Environment Variables

For production deployment:

```bash
# Set environment variables directly
export ANTHROPIC_API_KEY=your-key
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

### 3. Enable Human-in-the-Loop

For sensitive operations:

```python
assistant = PersonalAssistantSystem(enable_human_in_loop=True)
```

## Production Deployment

### Option 1: Local Server

```bash
# Install as service (Linux/macOS)
# Create systemd service file
sudo nano /etc/systemd/system/personal-assistant.service
```

Service file content:

```ini
[Unit]
Description=Personal Assistant AI
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/personal-assistant-ai
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run streamlit_app.py

[Install]
WantedBy=multi-user.target
```

Start service:

```bash
sudo systemctl enable personal-assistant
sudo systemctl start personal-assistant
```

### Option 2: Cloud Deployment (Streamlit Cloud)

1. Push code to GitHub (exclude credentials!)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect GitHub repository
4. Add secrets in Streamlit Cloud dashboard:
   - ANTHROPIC_API_KEY
   - Upload credentials.json as secret

### Option 3: Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["streamlit", "run", "streamlit_app.py"]
```

Build and run:

```bash
docker build -t personal-assistant .
docker run -p 8501:8501 \
  -e ANTHROPIC_API_KEY=your-key \
  -v ./credentials.json:/app/credentials.json \
  personal-assistant
```

## Monitoring and Maintenance

### LangSmith Integration (Optional)

For monitoring agent performance:

```bash
# Add to .env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-key
```

View traces at: https://smith.langchain.com/

### Backup Contact Data

```bash
# Regular backups
cp contacts.csv contacts_backup_$(date +%Y%m%d).csv

# Automated daily backup
# Add to crontab
0 0 * * * cp /path/to/contacts.csv /path/to/backups/contacts_$(date +\%Y\%m\%d).csv
```

### Update Dependencies

```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade langchain

# Update all packages
pip install -r requirements.txt --upgrade
```

## Performance Optimization

### 1. Response Caching

Add caching for frequently requested data:

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_contacts():
    # Implementation
    pass
```

### 2. Async Operations

For better performance with multiple requests:

```python
import asyncio
# Use async versions of API calls
```

### 3. Rate Limiting

Respect API rate limits:

```python
from time import sleep
# Add delays between requests if needed
```

## Next Steps

1. **Customize the system**
   - Modify prompts in `multi_agent_system.py`
   - Add new tools to agents
   - Customize UI in `streamlit_app.py`

2. **Extend functionality**
   - Add more integrations (Slack, Teams, etc.)
   - Implement recurring events
   - Add file attachment support

3. **Production hardening**
   - Add comprehensive error handling
   - Implement logging
   - Set up monitoring
   - Create automated tests

4. **Scale up**
   - Deploy to cloud
   - Add database for contacts
   - Implement user authentication
   - Support multiple users

## Support Resources

- **LangChain Docs**: https://python.langchain.com/docs/
- **Google Calendar API**: https://developers.google.com/calendar
- **Gmail API**: https://developers.google.com/gmail
- **Anthropic Docs**: https://docs.anthropic.com/
- **Streamlit Docs**: https://docs.streamlit.io/

## Troubleshooting Checklist

Before asking for help, verify:

- [ ] Python version 3.9+
- [ ] All dependencies installed
- [ ] credentials.json in root directory
- [ ] .env file exists with valid API key
- [ ] Google APIs enabled
- [ ] OAuth consent screen configured
- [ ] Successfully authenticated (token.pickle exists)
- [ ] No firewall blocking ports
- [ ] Virtual environment activated (if using)

---

**Deployment Complete!** 🎉

Your Personal Assistant AI is now ready to use. Start with simple commands and gradually explore more complex workflows.
