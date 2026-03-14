"""
Get Gmail Refresh Token for MCP Server
This extracts the refresh token needed for MCP email server.
"""
import sys
import json
from pathlib import Path

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
except ImportError:
    print("Installing packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "google-auth", "google-auth-oauthlib", 
                          "google-api-python-client", "-q"])
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

# Need send scope for MCP
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send'
]

def main():
    credentials_path = Path('crendentials.json')
    
    if not credentials_path.exists():
        print(f"ERROR: Credentials file not found: {credentials_path}")
        sys.exit(1)
    
    print("=" * 70)
    print("GMAIL MCP - GET REFRESH TOKEN")
    print("=" * 70)
    print("\nThis will get the refresh token needed for MCP email server.")
    print("\nA browser will open:")
    print("1. Sign in to Google")
    print("2. Click Advanced -> Go to (unsafe)")
    print("3. Click Allow (for Gmail access + sending)")
    print("\n" + "=" * 70)
    
    flow = InstalledAppFlow.from_client_secrets_file(
        credentials_path, SCOPES)
    
    print("\nOpening browser...")
    creds = flow.run_local_server(port=0, open_browser=True)
    
    # Extract refresh token
    refresh_token = creds.refresh_token
    
    if not refresh_token:
        print("\nERROR: No refresh token obtained!")
        print("Token info:", creds.to_json())
        sys.exit(1)
    
    print("\n" + "=" * 70)
    print("SUCCESS! Refresh Token Obtained")
    print("=" * 70)
    print(f"\nRefresh Token:\n{refresh_token}\n")
    print("=" * 70)
    
    # Save to file for easy copying
    token_file = Path('gmail_refresh_token.txt')
    with open(token_file, 'w') as f:
        f.write(refresh_token)
    
    print(f"\nToken also saved to: {token_file}")
    print("\nNEXT STEP:")
    print("1. Open mcp-config.json")
    print("2. Replace 'PENDING_AUTHENTICATION' with the token above")
    print("3. Copy mcp-config.json to:")
    print("   %APPDATA%\\..\\Local\\qwen-code\\mcp.json")
    print("\nOr run: qwen 'Configure MCP servers'")

if __name__ == '__main__':
    main()
