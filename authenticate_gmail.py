"""
Gmail Authentication - Console-based OAuth flow
Run this script to authenticate and generate token.json
"""

import sys
import webbrowser
from pathlib import Path

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

def authenticate():
    credentials_path = Path('credentials.json')
    token_path = Path('token.json')
    
    print("\n" + "=" * 70)
    print("  GMAIL API - CONSOLE OAUTH AUTHENTICATION")
    print("=" * 70)
    
    # Check credentials file
    if not credentials_path.exists():
        print(f"\n[ERROR] Credentials file not found: {credentials_path}")
        print("Download from: https://console.cloud.google.com/apis/credentials")
        print("Create: OAuth 2.0 Client ID > Application type: Desktop app")
        return False
    
    print(f"\n[OK] Credentials file: {credentials_path}")
    
    creds = None
    
    # Try to load existing token
    if token_path.exists():
        print(f"[INFO] Found existing token: {token_path}")
        try:
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
            if creds.valid:
                print("[OK] Token is valid")
            elif creds.expired and creds.refresh_token:
                print("[WARN] Token expired, attempting refresh...")
                try:
                    creds.refresh(Request())
                    print("[OK] Token refreshed successfully")
                except Exception as e:
                    print(f"[ERROR] Token refresh failed: {e}")
                    creds = None
            else:
                print("[WARN] Token invalid")
                creds = None
        except Exception as e:
            print(f"[ERROR] Failed to load token: {e}")
            creds = None
    
    # Need new authentication
    if not creds:
        print("\n" + "-" * 70)
        print("  OAUTH AUTHENTICATION REQUIRED")
        print("-" * 70)
        print("\n  Follow these steps:")
        print("  1. Open the URL shown below in your browser")
        print("  2. Sign in with your Google account")
        print("  3. Grant the requested permissions")
        print("  4. Copy the authorization code from the redirect page")
        print("  5. Paste the code back in this terminal\n")
        
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path,
                SCOPES,
                redirect_uri='urn:ietf:wg:oauth:2.0:oob'  # Out-of-band for console
            )
            
            auth_url, _ = flow.authorization_url(
                prompt='consent',
                access_type='offline',
                include_granted_scopes='true'
            )
            
            print("\n" + "=" * 70)
            print("  AUTHORIZATION URL:")
            print("=" * 70)
            print(f"\n  {auth_url}\n")
            print("=" * 70)
            
            # Try to open browser automatically
            print("\nAttempting to open browser automatically...")
            try:
                webbrowser.open(auth_url)
                print("[OK] Browser opened")
            except:
                print("[WARN] Could not open browser automatically")
                print("  Please copy and paste the URL manually")
            
            # Get authorization code
            auth_code = input("\nEnter the authorization code: ").strip()
            
            if not auth_code:
                print("\n[ERROR] No authorization code entered")
                return False
            
            # Exchange code for token
            print("\n[INFO] Exchanging authorization code for token...")
            flow.fetch_token(code=auth_code)
            creds = flow.credentials
            print("[OK] Token obtained successfully")
            
            # Save token
            with open(token_path, 'w', encoding='utf-8') as f:
                f.write(creds.to_json())
            print(f"[OK] Token saved to: {token_path}")
            
        except Exception as e:
            print(f"\n[ERROR] Authentication failed: {e}")
            print("\nTroubleshooting:")
            print("  - Ensure credentials.json is valid")
            print("  - Check that OAuth consent screen is configured")
            print("  - Verify Gmail API is enabled in Google Cloud Console")
            return False
    
    # Test API access
    print("\n" + "-" * 70)
    print("  TESTING GMAIL API ACCESS")
    print("-" * 70)
    
    try:
        service = build('gmail', 'v1', credentials=creds)
        profile = service.users().getProfile().execute()
        email = profile.get('emailAddress')
        
        print(f"\n[OK] Gmail API authentication successful!")
        print(f"[OK] Connected as: {email}")
        
        # Check emails
        results = service.users().messages().list(
            userId='me',
            q='is:unread',
            maxResults=3
        ).execute()
        
        messages = results.get('messages', [])
        print(f"\n[INFO] Found {len(messages)} unread emails")
        
        if messages:
            print("\n  Recent unread:")
            for msg in messages[:3]:
                msg_detail = service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'Subject']
                ).execute()
                headers = {h['name']: h['value'] for h in msg_detail['payload']['headers']}
                print(f"    - From: {headers.get('From', 'Unknown')[:50]}")
                print(f"      Subject: {headers.get('Subject', 'No Subject')[:50]}")
        
        print("\n" + "=" * 70)
        print("  AUTHENTICATION COMPLETE - TOKEN READY")
        print("=" * 70)
        print("\n  Next steps:")
        print("  1. Run Gmail Watcher:")
        print("     python watchers/gmail_watcher.py AI_Employee_Vault")
        print("\n  2. Or start all watchers:")
        print("     .\\scheduler\\start_watchers.ps1")
        print()
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] API test failed: {e}")
        return False


if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("  GMAIL WATCHER - AUTHENTICATION SETUP")
    print("=" * 70)
    
    success = authenticate()
    
    if success:
        print("\n[SUCCESS] Gmail Watcher is ready to use!\n")
        sys.exit(0)
    else:
        print("\n[FAILED] Authentication incomplete\n")
        sys.exit(1)
