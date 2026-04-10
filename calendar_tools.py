"""
Google Calendar Integration Tools
Implements calendar event management using Google Calendar API
"""

from datetime import datetime, timedelta
from typing import List, Optional
import pytz
from langchain.tools import tool
from google_auth import get_calendar_service
from data_tools import get_contact_emails


@tool
def create_calendar_event(
    title: str,
    start_time: str,
    end_time: str,
    attendees: List[str],
    description: str = "",
    location: str = ""
) -> str:
    """
    Create a calendar event in Google Calendar.
    
    Args:
        title: Event title/summary
        start_time: Start time in ISO format (e.g., "2024-02-15T14:00:00")
        end_time: End time in ISO format (e.g., "2024-02-15T15:00:00")
        attendees: List of email addresses
        description: Event description (optional)
        location: Event location (optional)
    
    Returns:
        Confirmation message with event details
    """
    try:
        service = get_calendar_service()
        
        # Parse datetime strings
        start_dt = datetime.fromisoformat(start_time)
        end_dt = datetime.fromisoformat(end_time)
        
        # Create event object
        event = {
            'summary': title,
            'location': location,
            'description': description,
            'start': {
                'dateTime': start_dt.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_dt.isoformat(),
                'timeZone': 'UTC',
            },
            'attendees': [{'email': email} for email in attendees],
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }
        
        # Insert event
        created_event = service.events().insert(
            calendarId='primary',
            body=event,
            sendUpdates='all'  # Send invitations to attendees
        ).execute()
        
        event_link = created_event.get('htmlLink')
        
        return (
            f"✓ Calendar event created successfully!\n\n"
            f"Title: {title}\n"
            f"Start: {start_time}\n"
            f"End: {end_time}\n"
            f"Attendees: {', '.join(attendees)}\n"
            f"Location: {location or 'Not specified'}\n"
            f"Link: {event_link}"
        )
    
    except Exception as e:
        return f"Error creating calendar event: {str(e)}"


@tool
def get_available_time_slots(
    date: str,
    duration_minutes: int,
    attendees: List[str] = None
) -> str:
    """
    Check available time slots on a specific date.
    
    Args:
        date: Date in ISO format (e.g., "2024-02-15")
        duration_minutes: Required duration in minutes
        attendees: Optional list of attendee emails to check their availability
    
    Returns:
        List of available time slots
    """
    try:
        service = get_calendar_service()
        
        # Parse date and set time bounds (9 AM to 6 PM)
        date_obj = datetime.fromisoformat(date)
        time_min = date_obj.replace(hour=9, minute=0, second=0).isoformat() + 'Z'
        time_max = date_obj.replace(hour=18, minute=0, second=0).isoformat() + 'Z'
        
        # Get busy times from primary calendar
        body = {
            "timeMin": time_min,
            "timeMax": time_max,
            "items": [{"id": "primary"}]
        }
        
        # Add attendees if provided
        if attendees:
            body["items"].extend([{"id": email} for email in attendees])
        
        freebusy = service.freebusy().query(body=body).execute()
        
        # Parse busy periods
        busy_periods = []
        for calendar_id, calendar_info in freebusy.get('calendars', {}).items():
            busy_periods.extend(calendar_info.get('busy', []))
        
        # Generate available slots
        available_slots = []
        current_time = datetime.fromisoformat(date).replace(hour=9, minute=0)
        end_of_day = datetime.fromisoformat(date).replace(hour=18, minute=0)
        
        while current_time + timedelta(minutes=duration_minutes) <= end_of_day:
            slot_start = current_time
            slot_end = current_time + timedelta(minutes=duration_minutes)
            
            # Check if slot conflicts with any busy period
            is_available = True
            for busy in busy_periods:
                busy_start = datetime.fromisoformat(busy['start'].replace('Z', '+00:00'))
                busy_end = datetime.fromisoformat(busy['end'].replace('Z', '+00:00'))
                
                if not (slot_end <= busy_start or slot_start >= busy_end):
                    is_available = False
                    break
            
            if is_available:
                available_slots.append(slot_start.strftime('%H:%M'))
            
            current_time += timedelta(minutes=30)  # Check every 30 minutes
        
        if not available_slots:
            return f"No available {duration_minutes}-minute slots found on {date}"
        
        return (
            f"Available {duration_minutes}-minute time slots on {date}:\n"
            + "\n".join(f"• {slot}" for slot in available_slots[:10])  # Limit to 10 slots
        )
    
    except Exception as e:
        return f"Error checking availability: {str(e)}"


@tool
def list_upcoming_events(days_ahead: int = 7) -> str:
    """
    List upcoming calendar events.
    
    Args:
        days_ahead: Number of days to look ahead (default: 7)
    
    Returns:
        List of upcoming events
    """
    try:
        service = get_calendar_service()
        
        # Get current time and end time
        now = datetime.utcnow().isoformat() + 'Z'
        end_time = (datetime.utcnow() + timedelta(days=days_ahead)).isoformat() + 'Z'
        
        # Get events
        events_result = service.events().list(
            calendarId='primary',
            timeMin=now,
            timeMax=end_time,
            maxResults=20,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        if not events:
            return f"No upcoming events in the next {days_ahead} days"
        
        output = f"Upcoming events (next {days_ahead} days):\n\n"
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            summary = event.get('summary', 'No title')
            attendees = event.get('attendees', [])
            
            output += f"• {summary}\n"
            output += f"  Time: {start}\n"
            if attendees:
                output += f"  Attendees: {len(attendees)}\n"
            output += "\n"
        
        return output.strip()
    
    except Exception as e:
        return f"Error listing events: {str(e)}"


@tool
def cancel_event(event_id: str) -> str:
    """
    Cancel a calendar event.
    
    Args:
        event_id: Google Calendar event ID
    
    Returns:
        Confirmation message
    """
    try:
        service = get_calendar_service()
        
        service.events().delete(
            calendarId='primary',
            eventId=event_id,
            sendUpdates='all'
        ).execute()
        
        return f"✓ Event {event_id} cancelled successfully"
    
    except Exception as e:
        return f"Error cancelling event: {str(e)}"
