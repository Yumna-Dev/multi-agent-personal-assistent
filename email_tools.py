"""
Gmail Integration Tools
Implements email sending and management using Gmail API
"""

import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from langchain.tools import tool
from google_auth import get_gmail_service
from data_tools import get_contact_emails


@tool
def send_email(
    to: List[str],
    subject: str,
    body: str,
    cc: List[str] = None,
    html: bool = False
) -> str:
    """
    Send an email via Gmail API.
    
    Args:
        to: List of recipient email addresses
        subject: Email subject line
        body: Email body content
        cc: List of CC email addresses (optional)
        html: Whether body is HTML format (default: False)
    
    Returns:
        Confirmation message with email details
    """
    try:
        service = get_gmail_service()
        
        # Create message
        message = MIMEMultipart()
        message['to'] = ', '.join(to)
        message['subject'] = subject
        
        if cc:
            message['cc'] = ', '.join(cc)
        
        # Add body
        if html:
            message.attach(MIMEText(body, 'html'))
        else:
            message.attach(MIMEText(body, 'plain'))
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Send message
        sent_message = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()
        
        return (
            f"✓ Email sent successfully!\n\n"
            f"To: {', '.join(to)}\n"
            f"Subject: {subject}\n"
            f"Message ID: {sent_message['id']}"
        )
    
    except Exception as e:
        return f"Error sending email: {str(e)}"


@tool
def draft_email(
    to: List[str],
    subject: str,
    body: str,
    cc: List[str] = None
) -> str:
    """
    Create an email draft in Gmail (saved but not sent).
    
    Args:
        to: List of recipient email addresses
        subject: Email subject line
        body: Email body content
        cc: List of CC email addresses (optional)
    
    Returns:
        Confirmation message with draft details
    """
    try:
        service = get_gmail_service()
        
        # Create message
        message = MIMEText(body)
        message['to'] = ', '.join(to)
        message['subject'] = subject
        
        if cc:
            message['cc'] = ', '.join(cc)
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Create draft
        draft = service.users().drafts().create(
            userId='me',
            body={'message': {'raw': raw_message}}
        ).execute()
        
        return (
            f"✓ Email draft created successfully!\n\n"
            f"To: {', '.join(to)}\n"
            f"Subject: {subject}\n"
            f"Draft ID: {draft['id']}"
        )
    
    except Exception as e:
        return f"Error creating draft: {str(e)}"


@tool
def search_emails(query: str, max_results: int = 10) -> str:
    """
    Search emails in Gmail.
    
    Args:
        query: Gmail search query (e.g., "from:alice subject:meeting")
        max_results: Maximum number of results to return (default: 10)
    
    Returns:
        List of matching emails
    """
    try:
        service = get_gmail_service()
        
        # Search for messages
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            return f"No emails found matching: {query}"
        
        output = f"Found {len(messages)} email(s):\n\n"
        
        for msg in messages:
            # Get message details
            msg_data = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'Subject', 'Date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in msg_data['payload']['headers']}
            
            output += f"• From: {headers.get('From', 'Unknown')}\n"
            output += f"  Subject: {headers.get('Subject', 'No subject')}\n"
            output += f"  Date: {headers.get('Date', 'Unknown')}\n\n"
        
        return output.strip()
    
    except Exception as e:
        return f"Error searching emails: {str(e)}"


@tool
def get_inbox_summary(max_results: int = 10) -> str:
    """
    Get a summary of recent inbox emails.
    
    Args:
        max_results: Maximum number of emails to include (default: 10)
    
    Returns:
        Summary of inbox emails
    """
    try:
        service = get_gmail_service()
        
        # Get recent messages
        results = service.users().messages().list(
            userId='me',
            labelIds=['INBOX'],
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            return "Inbox is empty"
        
        output = f"Recent inbox emails ({len(messages)}):\n\n"
        
        for msg in messages:
            # Get message details
            msg_data = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'Subject', 'Date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in msg_data['payload']['headers']}
            is_unread = 'UNREAD' in msg_data.get('labelIds', [])
            
            status = "📬 [UNREAD]" if is_unread else "📭"
            
            output += f"{status} From: {headers.get('From', 'Unknown')}\n"
            output += f"    Subject: {headers.get('Subject', 'No subject')}\n"
            output += f"    Date: {headers.get('Date', 'Unknown')}\n\n"
        
        return output.strip()
    
    except Exception as e:
        return f"Error getting inbox summary: {str(e)}"


@tool
def compose_professional_email(
    recipient_info: str,
    purpose: str,
    tone: str = "professional"
) -> str:
    """
    Generate a professional email draft based on requirements.
    This tool helps compose well-structured emails.
    
    Args:
        recipient_info: Information about recipient (name, title, etc.)
        purpose: Purpose of the email
        tone: Desired tone (professional, friendly, formal, casual)
    
    Returns:
        Generated email template
    """
    templates = {
        "professional": "I hope this email finds you well.\n\n{purpose}\n\nPlease let me know if you need any additional information.\n\nBest regards,",
        "friendly": "Hi there!\n\n{purpose}\n\nLooking forward to hearing from you!\n\nCheers,",
        "formal": "Dear {recipient},\n\n{purpose}\n\nThank you for your attention to this matter.\n\nRespectfully,",
        "casual": "Hey!\n\n{purpose}\n\nThanks!\n\n"
    }
    
    template = templates.get(tone.lower(), templates["professional"])
    
    body = template.format(
        recipient=recipient_info,
        purpose=purpose
    )
    
    return (
        f"Generated email template ({tone} tone):\n\n"
        f"---\n{body}\n---\n\n"
        f"You can use this as a base and modify as needed before sending."
    )
