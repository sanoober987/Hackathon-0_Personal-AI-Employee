"""
WhatsApp Watcher - Monitors WhatsApp Web for messages with keyword detection.

Uses Playwright for browser automation to monitor WhatsApp Web.
Creates action files for urgent messages, invoices, and payment requests.

Usage:
    python whatsapp_watcher.py /path/to/vault [session_path]

Note: Requires initial QR code login to WhatsApp Web.
"""

import sys
import json
import time
from pathlib import Path
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Missing required package. Install with:")
    print("  pip install playwright")
    print("  playwright install chromium")
    sys.exit(1)

from base_watcher import BaseWatcher


class WhatsAppWatcher(BaseWatcher):
    """
    Watches WhatsApp Web for new messages with keyword detection.
    """

    def __init__(self, vault_path: str, session_path: str = 'whatsapp_session'):
        """
        Initialize the WhatsApp watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (default: whatsapp_session)
        """
        super().__init__(vault_path, check_interval=30)

        self.session_path = Path(session_path)
        self.session_path.mkdir(parents=True, exist_ok=True)

        # Keywords to monitor
        self.keywords = {
            'urgent': ['urgent', 'asap', 'emergency', 'help', 'immediate'],
            'financial': ['invoice', 'payment', 'money', 'bill', 'price'],
            'business': ['meeting', 'project', 'deadline', 'client', 'contract'],
            'action': ['please', 'need', 'want', 'send', 'do']
        }

        self.processed_chats = set()
        self.last_message_times = {}

        self.logger.info(f'WhatsApp Watcher initialized')
        self.logger.info(f'Session path: {self.session_path}')

    def check_for_updates(self) -> list:
        """
        Check WhatsApp Web for new messages with keywords.

        Returns:
            list: List of message dicts with chat, text, timestamp
        """
        messages = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox'
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Navigate to WhatsApp Web
                self.logger.info('Navigating to WhatsApp Web...')
                page.goto('https://web.whatsapp.com', wait_until='networkidle')

                try:
                    # Wait for chat list to load
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                    self.logger.info('WhatsApp Web loaded successfully')

                    # Wait a bit for messages to load
                    time.sleep(3)

                    # Find all chat items
                    chat_items = page.query_selector_all('[data-testid="chat-list"] > div')

                    for chat in chat_items[:20]:  # Limit to first 20 chats
                        try:
                            # Get chat name
                            name_elem = chat.query_selector('[dir="auto"]')
                            if not name_elem:
                                continue
                            chat_name = name_elem.inner_text()

                            # Check for unread indicator
                            is_unread = False
                            unread_elem = chat.query_selector('[aria-label*="unread"]')
                            if unread_elem:
                                is_unread = True

                            # Get last message preview
                            msg_elem = chat.query_selector('span[title*="am"] + span, span[title*="pm"] + span')
                            if not msg_elem:
                                msg_elem = chat.query_selector('[dir="auto"]:last-child')

                            if msg_elem:
                                message_text = msg_elem.inner_text()

                                # Check for keywords
                                matched_keywords = self._check_keywords(message_text)

                                if matched_keywords and is_unread:
                                    messages.append({
                                        'chat': chat_name,
                                        'text': message_text,
                                        'keywords': matched_keywords,
                                        'timestamp': datetime.now().isoformat(),
                                        'unread': True
                                    })
                                    self.logger.info(f'Message from {chat_name}: keywords={matched_keywords}')

                        except Exception as e:
                            self.logger.debug(f'Error processing chat: {e}')
                            continue

                except PlaywrightTimeout:
                    self.logger.warning('Timeout waiting for WhatsApp Web to load')
                    self.logger.info('Please ensure you are logged in to WhatsApp Web')
                    self.logger.info('Run with --login flag to authenticate')

                finally:
                    # Close browser
                    browser.close()

        except Exception as e:
            self.logger.error(f'Error checking WhatsApp: {e}')

        return messages

    def create_action_file(self, message: dict) -> Path:
        """
        Create a metadata .md file for the WhatsApp message.

        Args:
            message: Dict with chat, text, keywords, timestamp

        Returns:
            Path: Path to the created action file
        """
        try:
            # Determine priority based on keywords
            priority = self._detect_priority(message['keywords'])

            # Determine category
            category = self._detect_category(message['keywords'])

            # Generate frontmatter
            frontmatter = self.generate_frontmatter(
                item_type='whatsapp',
                chat=f'"{message["chat"]}"',
                received=f'"{message["timestamp"]}"',
                priority=f'"{priority}"',
                category=f'"{category}"',
                keywords=f'"{", ".join(message["keywords"])}"',
                unread='true'
            )

            # Create content
            safe_chat = self._safe_filename(message['chat'])
            content = f'''{frontmatter}

# WhatsApp Message for Processing

## Message Information
- **Chat:** {message["chat"]}
- **Received:** {message["timestamp"]}
- **Priority:** {priority}
- **Category:** {category}
- **Status:** Unread

---

## Message Content

{message["text"]}

---

## Detected Keywords
{", ".join(message["keywords"])}

---

## Suggested Actions
- [ ] Read and understand message
- [ ] Determine required response
- [ ] Draft reply (if needed)
- [ ] Send reply via WhatsApp (requires approval)
- [ ] Mark as read after processing

---
*Auto-generated by WhatsAppWatcher*
'''

            # Write action file
            timestamp = datetime.now().strftime('%H%M%S')
            meta_path = self.needs_action / f'WHATSAPP_{safe_chat}_{timestamp}.md'
            meta_path.write_text(content, encoding='utf-8')

            # Track processed
            chat_key = f"{message['chat']}_{message['timestamp']}"
            self.mark_processed(chat_key)

            return meta_path

        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise

    def _check_keywords(self, text: str) -> list:
        """Check text for configured keywords."""
        text_lower = text.lower()
        matched = []

        for category, keywords in self.keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    matched.append(keyword)

        return matched

    def _detect_priority(self, keywords: list) -> str:
        """Detect message priority based on keywords."""
        urgent_keywords = ['urgent', 'asap', 'emergency', 'help', 'immediate']
        financial_keywords = ['invoice', 'payment', 'money', 'bill']

        for kw in keywords:
            if kw in urgent_keywords:
                return 'high'

        for kw in keywords:
            if kw in financial_keywords:
                return 'high'

        return 'normal'

    def _detect_category(self, keywords: list) -> str:
        """Detect message category based on keywords."""
        if any(kw in ['invoice', 'payment', 'money', 'bill'] for kw in keywords):
            return 'financial'

        if any(kw in ['meeting', 'project', 'deadline', 'client'] for kw in keywords):
            return 'business'

        if any(kw in ['urgent', 'asap', 'emergency', 'help'] for kw in keywords):
            return 'urgent'

        return 'general'

    def _safe_filename(self, text: str, max_length: int = 20) -> str:
        """Convert text to safe filename."""
        safe = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in text)
        return safe[:max_length]

    def login(self):
        """
        Interactive login to WhatsApp Web.
        Opens browser for QR code scanning.
        """
        self.logger.info('Starting WhatsApp Web login...')
        self.logger.info('Scan the QR code with your WhatsApp mobile app')
        self.logger.info('You have 60 seconds to scan the code')

        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_path),
                headless=False,  # Visible for QR scan
                args=['--disable-blink-features=AutomationControlled']
            )

            page = browser.pages[0] if browser.pages else browser.new_page()

            self.logger.info('Opening WhatsApp Web...')
            page.goto('https://web.whatsapp.com')

            self.logger.info('Waiting for login... (60 second timeout)')
            try:
                # Wait for main chat list (indicates login success)
                page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                self.logger.info('Login successful!')
                self.logger.info('Session saved. Future runs will use headless mode.')

                # Keep browser open for a few seconds
                time.sleep(3)

            except PlaywrightTimeout:
                self.logger.error('Login timeout. Please try again.')
                self.logger.error('Make sure to scan the QR code within 60 seconds.')

            finally:
                browser.close()


def main():
    """
    Main entry point for the WhatsApp watcher.
    """
    if len(sys.argv) < 2:
        print('Usage: python whatsapp_watcher.py <vault_path> [session_path] [--login]')
        print('')
        print('Arguments:')
        print('  vault_path     - Path to your Obsidian vault root')
        print('  session_path   - Path to store browser session (optional)')
        print('  --login        - Interactive login mode (scan QR code)')
        print('')
        print('Example:')
        print('  # First time login')
        print('  python whatsapp_watcher.py ./AI_Employee_Vault --login')
        print('')
        print('  # Start watching')
        print('  python whatsapp_watcher.py ./AI_Employee_Vault ./whatsapp_session')
        sys.exit(1)

    vault_path = sys.argv[1]

    # Check for login flag
    if '--login' in sys.argv:
        session_path = 'whatsapp_session'
        for arg in sys.argv[2:]:
            if not arg.startswith('--'):
                session_path = arg
                break

        watcher = WhatsAppWatcher(vault_path, session_path)
        watcher.login()
        return

    # Parse arguments
    session_path = 'whatsapp_session'
    if len(sys.argv) > 2 and not sys.argv[2].startswith('--'):
        session_path = sys.argv[2]

    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)

    # Create and run watcher
    watcher = WhatsAppWatcher(vault_path, session_path)
    watcher.run()


if __name__ == '__main__':
    main()
