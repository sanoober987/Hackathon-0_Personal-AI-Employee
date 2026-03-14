"""
Test Gmail Authentication - Verify OAuth and API access
Console-based OAuth flow for headless/remote environments
"""

import sys
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

def test_auth():
    credentials_path = Path('credentials.json')
    token_path = Path('token.json')
    
    print("=" * 60)
    print("GMAIL API AUTHENTICATION TEST (Console Mode)")
    print("=" * 60)
    
    # Check credentials file
    if not credentials_path.exists():
        print(f"\n[ERROR] Credentials file not found: {credentials_path}")
        print("Download from: https://console.cloud.google.com/apis/credentials")
        return False
    
    print(f"\n[OK] Credentials file found: {credentials_path}")
    
    creds = None
    
    # Try to load existing token
    if token_path.exists():
        print(f"[INFO] Loading existing token: {token_path}")
        try:
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
            print(f"[OK] Token loaded successfully")
        except Exception as e:
            print(f"[WARN] Failed to load token: {e}")
            creds = None
    
    # Refresh or obtain new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[INFO] Token expired, attempting refresh...")
            try:
                creds.refresh(Request())
                print("[OK] Token refreshed successfully")
            except Exception as e:
                print(f"[ERROR] Token refresh failed: {e}")
                creds = None
        
        if not creds:
            print("\n" + "=" * 60)
            print("STARTING OAUTH CONSOLE FLOW")
            print("=" * 60)
            print("\nThis is a CONSOLE-BASED OAuth flow (no browser popup).")
            print("\nSteps:")
            print("1. A URL will be printed below")
            print("2. Open the URL in your browser")
            print("3. Sign in and grant permissions")
            print("4. Copy the authorization code")
            print("5. Paste it back in this terminal\n")
            
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path,
                    SCOPES
                )
                
                # Use run_local_server with open_browser=False for console-based flow
                # This will print the URL instead of opening a browser
                creds = flow.run_local_server(
                    port=0,
                    open_browser=False,
                    prompt='consent'
                )
                
                print("\n[OK] OAuth flow completed successfully")
                
                # Save token
                with open(token_path, 'w', encoding='utf-8') as f:
                    f.write(creds.to_json())
                print(f"[OK] Token saved to: {token_path}")
                
            except Exception as e:
                print(f"\n[ERROR] OAuth flow failed: {e}")
                print("\nManual OAuth alternative:")
                print("1. Visit: https://console.cloud.google.com/apis/credentials")
                print("2. Create OAuth 2.0 Client ID (Desktop app)")
                print("3. Download credentials.json")
                return False
    
    # Build Gmail API service
    print("\n[INFO] Building Gmail API service...")
    service = build('gmail', 'v1', credentials=creds)
    
    # Test API access
    print("[INFO] Testing API access...")
    try:
        profile = service.users().getProfile().execute()
        email = profile.get('emailAddress')
        print(f"\n[OK] Gmail API authentication successful!")
        print(f"[OK] Connected to: {email}")
        
        # Check for unread emails
        print("\n[INFO] Checking for unread emails...")
        results = service.users().messages().list(
            userId='me',
            q='is:unread',
            maxResults=5
        ).execute()
        
        messages = results.get('messages', [])
        print(f"[OK] Found {len(messages)} unread emails")
        
        if messages:
            print("\nRecent unread emails:")
            for msg in messages[:3]:
                msg_detail = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'Subject']
                ).execute()
                
                headers = {h['name']: h['value'] for h in msg_detail['payload']['headers']}
                print(f"  - From: {headers.get('From', 'Unknown')}")
                print(f"    Subject: {headers.get('Subject', 'No Subject')}")
        
        print("\n" + "=" * 60)
        print("TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)
        print("\nGmail Watcher is now ready to use!")
        print("Run: python watchers/gmail_watcher.py AI_Employee_Vault")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] API test failed: {e}")
        return False


if __name__ == '__main__':
    success = test_auth()
    sys.exit(0 if success else 1)
