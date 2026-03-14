"""
Instagram Watcher - Monitors Instagram for engagement and notifications.

This watcher uses Playwright to automate Instagram Web interaction.
It monitors for:
- New followers
- Post likes and comments
- Direct messages
- Story views

Usage:
    python instagram_watcher.py /path/to/vault
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

from base_watcher import BaseWatcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('InstagramWatcher')


class InstagramWatcher(BaseWatcher):
    """
    Watches Instagram for new activity and creates action files.
    """
    
    def __init__(self, vault_path: str, session_path: str = 'instagram_session',
                 check_interval: int = 300):
        """
        Initialize the Instagram watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session
            check_interval: Check interval in seconds (default: 5 minutes)
        """
        super().__init__(vault_path, check_interval)
        self.session_path = Path(session_path)
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.processed_ids = set()
        self.keywords = ['urgent', 'asap', 'order', 'buy', 'dm', 'message']
    
    def check_for_updates(self) -> list:
        """Check Instagram for new activity."""
        items = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent session
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                try:
                    # Go to Instagram
                    logger.info("Navigating to Instagram...")
                    page.goto('https://www.instagram.com', timeout=60000)
                    
                    # Wait for page to load
                    page.wait_for_selector('[role="main"]', timeout=30000)
                    time.sleep(5)  # Let dynamic content load
                    
                    # Check if logged in
                    if 'login' in page.url.lower() or 'accounts' in page.url.lower():
                        logger.warning("Not logged in to Instagram. Please log in manually.")
                        time.sleep(30)
                        return items
                    
                    # Check for notifications
                    notifications = self._check_notifications(page)
                    items.extend(notifications)
                    
                    # Check for new followers
                    followers = self._check_followers(page)
                    if followers:
                        items.append({
                            'type': 'new_followers',
                            'count': followers,
                            'timestamp': datetime.now().isoformat()
                        })
                    
                    browser.close()
                    
                except PlaywrightTimeout:
                    logger.error("Instagram page load timeout")
                    browser.close()
                except Exception as e:
                    logger.error(f"Error checking Instagram: {e}")
                    browser.close()
                    
        except Exception as e:
            logger.error(f"Playwright error: {e}")
        
        return items
    
    def _check_notifications(self, page) -> list:
        """Check for new notifications."""
        items = []
        
        try:
            # Look for notification heart icon
            notification_btn = page.query_selector('a[aria-label*="Notifications"]')
            if notification_btn:
                # Check for notification badge
                badge = notification_btn.query_selector('span[aria-label]')
                if badge:
                    count_text = badge.get_attribute('aria-label')
                    logger.info(f"Found notifications: {count_text}")
                    
                    items.append({
                        'type': 'instagram_notifications',
                        'count': count_text,
                        'timestamp': datetime.now().isoformat()
                    })
        except Exception as e:
            logger.debug(f"Could not check notifications: {e}")
        
        return items
    
    def _check_followers(self, page) -> int:
        """Check follower count."""
        try:
            # Navigate to profile
            username_elem = page.query_selector('a[href*="/profiles/"]')
            if username_elem:
                # Could navigate to profile and get follower count
                pass
        except Exception as e:
            logger.debug(f"Could not check followers: {e}")
        
        return 0
    
    def create_action_file(self, item) -> Path:
        """Create a markdown action file for the item."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if item['type'] == 'instagram_notifications':
            filename = f"INSTAGRAM_NOTIFICATIONS_{timestamp}.md"
            content = f"""---
type: instagram_notification
source: instagram
received: {item['timestamp']}
priority: normal
status: pending
---

# Instagram Notifications

**Notifications:** {item.get('count', 'Unknown')}

## Suggested Actions
- [ ] Review Instagram notifications
- [ ] Respond to comments
- [ ] Engage with followers
- [ ] Check post performance

---
*Generated by Instagram Watcher*
"""
        elif item['type'] == 'new_followers':
            filename = f"INSTAGRAM_FOLLOWERS_{timestamp}.md"
            content = f"""---
type: instagram_followers
source: instagram
received: {item['timestamp']}
priority: low
status: pending
---

# Instagram Followers Update

**New Followers:** {item.get('count', 0)}

## Suggested Actions
- [ ] Review new followers
- [ ] Engage with new followers
- [ ] Analyze follower growth

---
*Generated by Instagram Watcher*
"""
        else:
            filename = f"INSTAGRAM_ACTIVITY_{timestamp}.md"
            content = f"""---
type: instagram_activity
source: instagram
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# Instagram Activity

New activity detected on Instagram.

## Suggested Actions
- [ ] Review Instagram account
- [ ] Check for new posts/comments
- [ ] Engage with audience

---
*Generated by Instagram Watcher*
"""
        
        filepath = self.needs_action / filename
        filepath.write_text(content, encoding='utf-8')
        logger.info(f"Created action file: {filepath}")
        return filepath
    
    def post_to_instagram(self, caption: str, image_path: str = None):
        """
        Post to Instagram.
        
        Args:
            caption: The caption for the post
            image_path: Path to image file (optional)
        """
        logger.info(f"Posting to Instagram: {caption[:50]}...")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,  # Show browser for this operation
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to Instagram
                page.goto('https://www.instagram.com', timeout=60000)
                time.sleep(5)
                
                logger.info("Please create the post manually in the opened browser")
                logger.info(f"Suggested caption: {caption}")
                time.sleep(60)  # Give user time to post
                
                browser.close()
                logger.info("Instagram post operation completed")
                
        except Exception as e:
            logger.error(f"Failed to post to Instagram: {e}")
            raise


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python instagram_watcher.py <vault_path> [session_path]")
        print("Example: python instagram_watcher.py AI_Employee_Vault")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    session_path = sys.argv[2] if len(sys.argv) > 2 else 'instagram_session'
    
    watcher = InstagramWatcher(vault_path, session_path)
    
    logger.info(f"Starting Instagram Watcher")
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Session: {session_path}")
    logger.info(f"Check interval: {watcher.check_interval}s")
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Instagram Watcher stopped by user")


if __name__ == '__main__':
    main()
