"""
Gmail Watcher - Monitors Gmail for new and important emails.

When new emails arrive, this watcher:
1. Detects unread/important messages
2. Extracts email content and metadata
3. Creates .md action files in /Needs_Action folder
4. AI Employee processes these files autonomously

Usage:
    python gmail_watcher.py /path/to/vault /path/to/credentials.json
"""

import sys
import base64
from pathlib import Path
from email import message_from_bytes
from datetime import datetime

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from google.auth.transport.requests import Request
except ImportError:
    print("Missing required packages. Install with:")
    print("  pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

from base_watcher import BaseWatcher


# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify']


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail inbox for new messages and creates action files.
    """

    def __init__(self, vault_path: str, credentials_path: str, token_path: str = 'token.json'):
        super().__init__(vault_path, check_interval=120)
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service = None
        self.processed_ids = set()

        # Authenticate
        self._authenticate()

        self.logger.info(f'Gmail Watcher initialized')
        self.logger.info(f'Credentials: {self.credentials_path}')
        self.logger.info(f'Token: {self.token_path}')

    def _authenticate(self):
        """Authenticate with Gmail API using console-based OAuth flow."""
        creds = None

        # Load existing token if available
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
                self.logger.info(f'Loaded existing token from {self.token_path}')
            except Exception as e:
                self.logger.warning(f'Failed to load existing token: {e}')
                creds = None

        # Refresh or obtain new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    self.logger.info('Refreshing expired token...')
                    creds.refresh(Request())
                    self.logger.info('Token refreshed successfully')
                except Exception as e:
                    self.logger.error(f'Token refresh failed: {e}')
                    creds = None

            if not creds:
                self.logger.info('Starting OAuth console flow...')
                self.logger.info(f'Using credentials file: {self.credentials_path}')

                # Validate credentials file exists
                if not self.credentials_path.exists():
                    self.logger.error(f'Credentials file not found: {self.credentials_path}')
                    self.logger.error('Please ensure credentials.json exists in the project root')
                    self.logger.error('Download from: https://console.cloud.google.com/apis/credentials')
                    raise FileNotFoundError(f'Credentials file not found: {self.credentials_path}')

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path,
                        SCOPES
                    )

                    # Use run_local_server with open_browser=False for console-based OAuth
                    # This prints the URL instead of opening a browser (works in headless/remote)
                    self.logger.info('')
                    self.logger.info('=' * 70)
                    self.logger.info('  GMAIL OAUTH AUTHENTICATION')
                    self.logger.info('=' * 70)
                    self.logger.info('  A URL will be printed below.')
                    self.logger.info('  1. Open the URL in your browser')
                    self.logger.info('  2. Sign in and grant permissions')
                    self.logger.info('  3. Copy the authorization code')
                    self.logger.info('  4. Paste it in this terminal')
                    self.logger.info('=' * 70)

                    creds = flow.run_local_server(
                        port=0,
                        open_browser=False,  # Don't auto-open browser (console mode)
                        prompt='consent'  # Force consent to get refresh token
                    )

                    self.logger.info('OAuth flow completed successfully')

                except Exception as e:
                    self.logger.error(f'OAuth flow failed: {e}')
                    raise

            # Save token for future use
            if creds and creds.token:
                try:
                    self.token_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(self.token_path, 'w', encoding='utf-8') as token_file:
                        token_file.write(creds.to_json())
                    self.logger.info(f'Token saved to {self.token_path}')
                except Exception as e:
                    self.logger.error(f'Failed to save token: {e}')

        # Build Gmail API service
        if creds and creds.valid:
            self.service = build('gmail', 'v1', credentials=creds)
            self.logger.info('Gmail API authentication successful')
        else:
            self.logger.error('Authentication failed: No valid credentials obtained')
            raise Exception('Gmail API authentication failed')

    def check_for_updates(self) -> list:
        """Check for new unread/important emails."""
        if not self.service:
            self.logger.error('Gmail service not initialized')
            return []

        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            # Filter already processed
            new_messages = [m for m in messages if m['id'] not in self.processed_ids]

            if new_messages:
                self.logger.info(f'Found {len(new_messages)} new messages')

            return new_messages

        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def create_action_file(self, message: dict) -> Path:
        """Create a metadata .md file for the email."""
        try:
            msg = self.service.users().messages().get(
                userId='me',
                id=message['id'],
                format='full'
            ).execute()

            headers = {h['name']: h['value'] for h in msg['payload']['headers']}
            from_addr = headers.get('From', 'Unknown')
            to_addr = headers.get('To', '')
            subject = headers.get('Subject', 'No Subject')
            date = headers.get('Date', '')

            body = self._extract_body(msg)

            priority = self._detect_priority(subject, body)
            category = self._detect_category(subject, body)

            frontmatter = self.generate_frontmatter(
                item_type='email',
                from_address=f'"{from_addr}"',
                to_address=f'"{to_addr}"',
                subject=f'"{subject}"',
                received=f'"{date}"',
                priority=f'"{priority}"',
                category=f'"{category}"',
                message_id=f'"{message["id"]}"'
            )

            content = f"""{frontmatter}

# Email for Processing

## Email Information
- **From:** {from_addr}
- **To:** {to_addr}
- **Subject:** {subject}
- **Date:** {date}
- **Priority:** {priority}
- **Category:** {category}

---

## Email Content

{body}

---

## Suggested Actions
- [ ] Read and understand email
- [ ] Determine required response
- [ ] Draft reply (if needed)
- [ ] Take action (if needed)
- [ ] Archive email after processing

---
*Auto-generated by GmailWatcher*
"""

            safe_subject = self._safe_filename(subject)
            meta_path = self.needs_action / f'EMAIL_{message["id"]}_{safe_subject}.md'
            meta_path.write_text(content, encoding='utf-8')

            self._mark_as_read(message['id'])
            self.mark_processed(message['id'])

            return meta_path

        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise

    def _extract_body(self, msg: dict) -> str:
        """Extract email body (handles nested MIME parts)."""
        try:
            def get_text(parts):
                for part in parts:
                    if part.get('mimeType') == 'text/plain' and 'data' in part.get('body', {}):
                        return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    if part.get('parts'):
                        result = get_text(part['parts'])
                        if result:
                            return result
                return None

            if 'parts' in msg['payload']:
                body = get_text(msg['payload']['parts'])
            else:
                body_data = msg['payload'].get('body', {}).get('data')
                body = base64.urlsafe_b64decode(body_data).decode('utf-8') if body_data else None

            return body or '[No text content or unable to decode]'
        except Exception as e:
            self.logger.error(f'Error extracting body: {e}')
            return '[Error extracting email body]'

    def _detect_priority(self, subject: str, body: str) -> str:
        text = (subject + ' ' + body).lower()
        high = ['urgent', 'asap', 'emergency', 'immediate', 'important']
        normal = ['meeting', 'update', 'info', 'question']
        low = ['newsletter', 'promo', 'unsubscribe']

        for word in high:
            if word in text: return 'high'
        for word in low:
            if word in text: return 'low'
        for word in normal:
            if word in text: return 'normal'
        return 'normal'

    def _detect_category(self, subject: str, body: str) -> str:
        text = (subject + ' ' + body).lower()
        categories = {
            'financial': ['invoice', 'payment', 'bill', 'money', 'price'],
            'meeting': ['meeting', 'schedule', 'calendar', 'appointment'],
            'project': ['project', 'task', 'deadline', 'deliverable'],
            'support': ['help', 'issue', 'problem', 'error', 'bug'],
        }
        for category, keywords in categories.items():
            for word in keywords:
                if word in text:
                    return category
        return 'general'

    def _safe_filename(self, text: str, max_length: int = 30) -> str:
        safe = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in text)
        return safe[:max_length]

    def _mark_as_read(self, message_id: str):
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            self.logger.info(f'Marked message {message_id} as read')
        except Exception as e:
            self.logger.error(f'Error marking message as read: {e}')


def main():
    if len(sys.argv) < 2:
        print('Usage: python gmail_watcher.py <vault_path> [credentials_path] [token_path]')
        sys.exit(1)

    vault_path = sys.argv[1]
    credentials_path = sys.argv[2] if len(sys.argv) > 2 else 'credentials.json'
    token_path = sys.argv[3] if len(sys.argv) > 3 else 'token.json'

    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)

    if not Path(credentials_path).exists():
        print(f'Error: Credentials file does not exist: {credentials_path}')
        sys.exit(1)

    watcher = GmailWatcher(vault_path, credentials_path, token_path)
    watcher.run()


if __name__ == '__main__':
    main()