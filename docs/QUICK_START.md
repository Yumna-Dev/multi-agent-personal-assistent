# Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

### Step 2: Get API Keys (2 min)

1. **Anthropic API Key**
   - Go to: https://console.anthropic.com/
   - Create account or sign in
   - Generate API key
   - Copy key

2. **Google Cloud Setup**
   - Go to: https://console.cloud.google.com/
   - Create new project
   - Enable: Google Calendar API + Gmail API
   - Create OAuth credentials (Desktop app)
   - Download as `credentials.json`

### Step 3: Configure (1 min)

```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# Place credentials.json in root directory
```

### Step 4: Authenticate (1 min)

```bash
python google_auth.py
# Browser will open for Google sign-in
# Grant calendar and email permissions
```

### Step 5: Launch! (<1 min)

```bash
streamlit run streamlit_app.py
```

## First Commands to Try

### In the Chat Interface:

1. **View Calendar**
   ```
   Show me my upcoming events
   ```

2. **Check Inbox**
   ```
   What emails do I have?
   ```

3. **Search Contacts**
   ```
   Find all engineers in my contacts
   ```

4. **Schedule Meeting**
   ```
   Schedule a team meeting tomorrow at 2pm for 1 hour
   ```

5. **Send Email**
   ```
   Send Alice a reminder about the meeting
   ```

6. **Complex Request**
   ```
   Schedule a meeting with Bob next Tuesday at 3pm and 
   send him an email about the project proposal
   ```

## Common Workflows

### 1. Schedule and Notify

```
Schedule a design review meeting next Wednesday at 2pm 
with Alice, Bob, and Carol. Send them an email with the 
agenda: discuss new mockups, review timeline, and assign tasks.
```

### 2. Find Time and Schedule

```
Find a 1-hour slot tomorrow afternoon for a meeting with 
the engineering team, then send them a calendar invite.
```

### 3. Add Contact and Schedule

```
Add Sarah (sarah@example.com, Product Manager) to my contacts, 
then schedule a 1-on-1 with her for next Monday at 10am.
```

## Tips

- Use natural language - the AI understands context
- Be specific about dates and times
- Include all relevant details in one request
- Use "tomorrow", "next Tuesday" instead of dates
- Enable HITL for important operations

## Troubleshooting

**"Can't connect to Google"**
- Run `python google_auth.py` again
- Check `credentials.json` is present
- Grant all requested permissions

**"API key error"**
- Verify `.env` file exists
- Check API key is correct
- No quotes around the key

**"No contacts found"**
- `contacts.csv` should be in root directory
- Check file has proper format (email,name,designation)
- Add contacts through UI or edit CSV directly

## Next Steps

1. Explore the Streamlit UI tabs
2. Try different natural language requests
3. Enable Human-in-the-Loop for sensitive actions
4. Customize contact database
5. Integrate with your actual calendar

Enjoy your AI Personal Assistant! 🚀
