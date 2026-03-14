"""
Email MCP Server - Local Implementation
Sends emails via Gmail API using MCP protocol.
"""
import os
import sys
import json
import base64
from pathlib import Path
from email.mime.text import MIMEText

try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import reauth
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "google-auth", "google-auth-oauthlib", 
                          "google-api-python-client", "-q"])
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

# Get credentials from environment
CLIENT_ID = os.environ.get('GMAIL_CLIENT_ID', '')
CLIENT_SECRET = os.environ.get('GMAIL_CLIENT_SECRET', '')
REFRESH_TOKEN = os.environ.get('GMAIL_REFRESH_TOKEN', '')

SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]

def get_gmail_service():
    """Create Gmail API service."""
    if not all([CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN]):
        raise ValueError("Missing Gmail credentials")

    # Create credentials from refresh token
    creds = Credentials(
        None,
        refresh_token=REFRESH_TOKEN,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        scopes=SCOPES
    )

    # Refresh to get access token
    try:
        creds.refresh(Request())
    except Exception as e:
        raise Exception(f"Token refresh failed: {e}")

    # Build service with cache_discovery=False to avoid parameter issues
    service = build('gmail', 'v1', credentials=creds, cache_discovery=False)
    return service

def create_message(to: str, subject: str, body: str, cc: str = None):
    """Create email message."""
    message = MIMEText(body)
    message['to'] = to
    message['subject'] = subject
    if cc:
        message['cc'] = cc
    
    return {'raw': base64.urlsafe_b64encode(message.as_bytes()).decode()}

def send_email(to: str, subject: str, body: str, cc: str = None):
    """Send email via Gmail API."""
    service = get_gmail_service()
    message = create_message(to, subject, body, cc)
    
    try:
        sent_message = service.users().messages().send(
            userId='me',
            body=message
        ).execute()
        
        return {
            'success': True,
            'message_id': sent_message['id'],
            'thread_id': sent_message['threadId']
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def draft_email(to: str, subject: str, body: str, cc: str = None):
    """Create draft email."""
    service = get_gmail_service()
    message = create_message(to, subject, body, cc)
    
    try:
        draft = service.users().drafts().create(
            userId='me',
            body={'message': message}
        ).execute()
        
        return {
            'success': True,
            'draft_id': draft['id']
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def search_emails(query: str, max_results: int = 10):
    """Search Gmail."""
    service = get_gmail_service()
    
    try:
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        
        # Get message details
        emails = []
        for msg in messages[:max_results]:
            detail = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['from', 'subject', 'date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in detail['payload']['headers']}
            emails.append({
                'id': detail['id'],
                'threadId': detail['threadId'],
                'from': headers.get('From', ''),
                'subject': headers.get('Subject', ''),
                'date': headers.get('Date', '')
            })
        
        return {
            'success': True,
            'count': len(emails),
            'emails': emails
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# MCP Protocol Handlers

def handle_tool_call(tool_name: str, arguments: dict):
    """Handle MCP tool call."""
    try:
        if tool_name == 'send_email':
            result = send_email(
                to=arguments.get('to', ''),
                subject=arguments.get('subject', ''),
                body=arguments.get('body', ''),
                cc=arguments.get('cc')
            )
        elif tool_name == 'draft_email':
            result = draft_email(
                to=arguments.get('to', ''),
                subject=arguments.get('subject', ''),
                body=arguments.get('body', ''),
                cc=arguments.get('cc')
            )
        elif tool_name == 'search_emails':
            result = search_emails(
                query=arguments.get('query', ''),
                max_results=arguments.get('maxResults', 10)
            )
        else:
            result = {
                'success': False,
                'error': f'Unknown tool: {tool_name}'
            }
        
        return result
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def main():
    """MCP Server main loop."""
    print("Email MCP Server started", file=sys.stderr)
    print(f"Client ID: {CLIENT_ID[:20]}...", file=sys.stderr)
    print(f"Refresh Token: {REFRESH_TOKEN[:20]}...", file=sys.stderr)
    
    # Read commands from stdin
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            
            # Handle different request types
            if request.get('method') == 'initialize':
                response = {
                    'jsonrpc': '2.0',
                    'id': request.get('id'),
                    'result': {
                        'protocolVersion': '2024-11-05',
                        'capabilities': {
                            'tools': {}
                        },
                        'serverInfo': {
                            'name': 'email-mcp-server',
                            'version': '1.0.0'
                        }
                    }
                }
            elif request.get('method') == 'tools/call':
                tool_name = request.get('params', {}).get('name', '')
                arguments = request.get('params', {}).get('arguments', {})
                
                result = handle_tool_call(tool_name, arguments)
                
                response = {
                    'jsonrpc': '2.0',
                    'id': request.get('id'),
                    'result': {
                        'content': [
                            {
                                'type': 'text',
                                'text': json.dumps(result, indent=2)
                            }
                        ]
                    }
                }
            else:
                response = {
                    'jsonrpc': '2.0',
                    'id': request.get('id'),
                    'error': {
                        'code': -32601,
                        'message': 'Method not found'
                    }
                }
            
            # Send response
            print(json.dumps(response), flush=True)
            
        except json.JSONDecodeError:
            continue
        except Exception as e:
            error_response = {
                'jsonrpc': '2.0',
                'id': None,
                'error': {
                    'code': -32603,
                    'message': str(e)
                }
            }
            print(json.dumps(error_response), flush=True)

if __name__ == '__main__':
    main()
