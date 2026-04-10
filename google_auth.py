"""
Google API Authentication Helper
Handles OAuth2 authentication for Google Calendar and Gmail APIs
"""

import os
import pickle
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Define the scopes required for Calendar and Gmail
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
]

TOKEN_FILE = 'token.pickle'
CREDENTIALS_FILE = 'credentials.json'


def get_google_credentials():
    """
    Get or refresh Google API credentials.
    
    Returns:
        Credentials object for Google API authentication
    """
    creds = None
    
    # Check if token file exists
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    # If credentials are invalid or don't exist, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"'{CREDENTIALS_FILE}' not found. "
                    "Please download OAuth credentials from Google Cloud Console."
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        # Save credentials for future use
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    
    return creds


def get_calendar_service():
    """
    Get authenticated Google Calendar service.
    
    Returns:
        Google Calendar API service object
    """
    creds = get_google_credentials()
    return build('calendar', 'v3', credentials=creds)


def get_gmail_service():
    """
    Get authenticated Gmail service.
    
    Returns:
        Gmail API service object
    """
    creds = get_google_credentials()
    return build('gmail', 'v1', credentials=creds)


def test_connection():
    """
    Test Google API connection by attempting to authenticate.
    
    Returns:
        dict: Status of connection test
    """
    try:
        calendar_service = get_calendar_service()
        gmail_service = get_gmail_service()
        
        # Test Calendar API
        calendar_list = calendar_service.calendarList().list(maxResults=1).execute()
        
        # Test Gmail API
        profile = gmail_service.users().getProfile(userId='me').execute()
        
        return {
            'success': True,
            'calendar': True,
            'gmail': True,
            'email': profile.get('emailAddress', 'Unknown'),
            'message': 'Successfully connected to Google APIs'
        }
    except Exception as e:
        return {
            'success': False,
            'calendar': False,
            'gmail': False,
            'message': f'Connection failed: {str(e)}'
        }


if __name__ == '__main__':
    # Test the connection
    result = test_connection()
    print(result)
