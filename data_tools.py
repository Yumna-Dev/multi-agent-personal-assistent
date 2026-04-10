"""
Data Management Tools
Handles reading/writing contact data from local CSV file
"""

import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional
from langchain.tools import tool


CONTACTS_FILE = 'contacts.csv'


def ensure_contacts_file():
    """Ensure contacts file exists with proper headers"""
    if not Path(CONTACTS_FILE).exists():
        df = pd.DataFrame(columns=['email', 'name', 'designation'])
        df.to_csv(CONTACTS_FILE, index=False)


@tool
def search_contacts(query: str) -> str:
    """
    Search contacts by name, email, or designation.
    
    Args:
        query: Search term (name, email, or designation)
    
    Returns:
        Formatted string with matching contacts
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        
        # Case-insensitive search across all columns
        mask = df.apply(
            lambda row: row.astype(str).str.contains(query, case=False).any(),
            axis=1
        )
        results = df[mask]
        
        if results.empty:
            return f"No contacts found matching '{query}'"
        
        # Format results
        output = f"Found {len(results)} contact(s):\n\n"
        for _, row in results.iterrows():
            output += f"• {row['name']} ({row['designation']})\n  Email: {row['email']}\n\n"
        
        return output.strip()
    
    except Exception as e:
        return f"Error searching contacts: {str(e)}"


@tool
def get_all_contacts() -> str:
    """
    Get all contacts from the database.
    
    Returns:
        Formatted string with all contacts
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        
        if df.empty:
            return "No contacts in database"
        
        output = f"Total contacts: {len(df)}\n\n"
        for _, row in df.iterrows():
            output += f"• {row['name']} ({row['designation']})\n  Email: {row['email']}\n\n"
        
        return output.strip()
    
    except Exception as e:
        return f"Error retrieving contacts: {str(e)}"


@tool
def add_contact(email: str, name: str, designation: str) -> str:
    """
    Add a new contact to the database.
    
    Args:
        email: Contact's email address
        name: Contact's full name
        designation: Contact's job title/designation
    
    Returns:
        Confirmation message
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        
        # Check if email already exists
        if email in df['email'].values:
            return f"Contact with email '{email}' already exists"
        
        # Add new contact
        new_contact = pd.DataFrame([{
            'email': email,
            'name': name,
            'designation': designation
        }])
        
        df = pd.concat([df, new_contact], ignore_index=True)
        df.to_csv(CONTACTS_FILE, index=False)
        
        return f"Successfully added {name} ({designation}) with email {email}"
    
    except Exception as e:
        return f"Error adding contact: {str(e)}"


@tool
def update_contact(email: str, name: Optional[str] = None, designation: Optional[str] = None) -> str:
    """
    Update an existing contact's information.
    
    Args:
        email: Contact's email address (identifier)
        name: New name (optional)
        designation: New designation (optional)
    
    Returns:
        Confirmation message
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        
        # Find contact
        if email not in df['email'].values:
            return f"No contact found with email '{email}'"
        
        # Update fields
        if name:
            df.loc[df['email'] == email, 'name'] = name
        if designation:
            df.loc[df['email'] == email, 'designation'] = designation
        
        df.to_csv(CONTACTS_FILE, index=False)
        
        updates = []
        if name:
            updates.append(f"name to '{name}'")
        if designation:
            updates.append(f"designation to '{designation}'")
        
        return f"Updated {email}: {', '.join(updates)}"
    
    except Exception as e:
        return f"Error updating contact: {str(e)}"


@tool
def delete_contact(email: str) -> str:
    """
    Delete a contact from the database.
    
    Args:
        email: Contact's email address
    
    Returns:
        Confirmation message
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        
        # Check if contact exists
        if email not in df['email'].values:
            return f"No contact found with email '{email}'"
        
        # Get contact info before deletion
        contact = df[df['email'] == email].iloc[0]
        name = contact['name']
        
        # Delete contact
        df = df[df['email'] != email]
        df.to_csv(CONTACTS_FILE, index=False)
        
        return f"Successfully deleted contact: {name} ({email})"
    
    except Exception as e:
        return f"Error deleting contact: {str(e)}"


def get_contact_emails(names_or_designations: List[str]) -> List[str]:
    """
    Helper function to get email addresses from names or designations.
    Used internally by other agents.
    
    Args:
        names_or_designations: List of names or job titles
    
    Returns:
        List of email addresses
    """
    ensure_contacts_file()
    
    try:
        df = pd.read_csv(CONTACTS_FILE)
        emails = []
        
        for query in names_or_designations:
            # Search in both name and designation
            mask = (
                df['name'].str.contains(query, case=False, na=False) |
                df['designation'].str.contains(query, case=False, na=False)
            )
            matches = df[mask]
            
            if not matches.empty:
                emails.extend(matches['email'].tolist())
        
        return list(set(emails))  # Remove duplicates
    
    except Exception as e:
        print(f"Error getting contact emails: {e}")
        return []
