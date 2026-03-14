"""
Twitter/X Watcher - Monitors Twitter for mentions and enables automated posting.

Uses Playwright for browser automation to:
1. Monitor Twitter notifications (mentions, likes, retweets)
2. Post automated tweets for business updates
3. Track engagement metrics

Usage:
    python twitter_watcher.py /path/to/vault [session_path] [--login]
    python twitter_watcher.py /path/to/vault --tweet "Your tweet content"

Note: Requires initial login to Twitter/X. Session is persisted for reuse.
"""

import sys
import os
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


class TwitterWatcher(BaseWatcher):
    """
    Watches Twitter/X for notifications and enables automated posting.
    """

    def __init__(self, vault_path: str, session_path: str = None):
        """
        Initialize the Twitter watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (or None to use Chrome Default profile)
        """
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes

        # Use Chrome Default profile for persistent login
        if session_path is None:
            self.session_path = Path(os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\User Data\Default'))
            self.logger.info('Using Chrome Default profile for persistent login')
        else:
            self.session_path = Path(session_path)
            self.session_path.mkdir(parents=True, exist_ok=True)

        # Keywords to monitor for business opportunities
        self.keywords = {
            'opportunity': ['hiring', 'looking', 'need', 'opportunity', 'project', 'freelance'],
            'engagement': ['thanks', 'great', 'love', 'insightful', 'helpful'],
            'business': ['business', 'startup', 'product', 'launch', 'announcement'],
            'tech': ['AI', 'automation', 'tech', 'software', 'developer']
        }

        self.processed_tweets = set()
        self.logger.info(f'Twitter Watcher initialized')
        self.logger.info(f'Session path: {self.session_path}')

    def check_for_updates(self) -> list:
        """
        Check Twitter for new notifications and engagement.

        Returns:
            list: List of notification dicts
        """
        notifications = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-web-security'
                    ],
                    ignore_default_args=['--enable-automation']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Navigate to Twitter homepage
                self.logger.info('Navigating to Twitter/X...')
                try:
                    page.set_viewport_size({'width': 1920, 'height': 1080})
                    page.goto('https://twitter.com/home', wait_until='networkidle', timeout=60000)
                    time.sleep(8)  # Wait for page to stabilize

                    # Check if we're on login page
                    current_url = page.url
                    self.logger.info(f'Current URL: {current_url}')

                    if 'login' in current_url.lower() or 'signin' in current_url.lower():
                        self.logger.warning('Not logged in. Session may have expired.')
                        self.logger.info('Please run: python twitter_watcher.py <vault> --login')
                        browser.close()
                        return notifications

                    self.logger.info('Twitter feed loaded successfully')

                    # Check for notifications bell
                    try:
                        notification_bell = page.query_selector('[aria-label*="notification"]')
                        if notification_bell:
                            bell_text = notification_bell.inner_text()
                            self.logger.info(f'Notification bell: {bell_text}')
                    except Exception:
                        pass

                    # Get recent tweets from timeline
                    tweets = page.query_selector_all('[data-testid="tweet"]')

                    for tweet in tweets[:15]:  # Limit to first 15 tweets
                        try:
                            # Extract tweet content
                            content_elem = tweet.query_selector('[data-testid="tweetText"]')
                            if not content_elem:
                                continue

                            tweet_content = content_elem.inner_text()

                            # Check for keywords
                            matched_keywords = self._check_keywords(tweet_content)

                            if matched_keywords:
                                # Extract engagement info
                                likes = 0
                                retweets = 0
                                replies = 0

                                # Get all engagement elements
                                engagement_items = tweet.query_selector_all('[role="group"]')
                                for item in engagement_items:
                                    item_text = item.inner_text().lower()
                                    try:
                                        if 'like' in item_text:
                                            likes = self._parse_number(item_text)
                                        elif 'retweet' in item_text or 'repost' in item_text:
                                            retweets = self._parse_number(item_text)
                                        elif 'reply' in item_text:
                                            replies = self._parse_number(item_text)
                                    except:
                                        pass

                                notifications.append({
                                    'type': 'tweet',
                                    'content': tweet_content[:500],  # Limit length
                                    'keywords': matched_keywords,
                                    'likes': likes,
                                    'retweets': retweets,
                                    'replies': replies,
                                    'timestamp': datetime.now().isoformat()
                                })
                                self.logger.info(f'Tweet found with keywords: {matched_keywords}')

                        except Exception as e:
                            self.logger.debug(f'Error processing tweet: {e}')
                            continue

                except PlaywrightTimeout:
                    self.logger.warning('Timeout waiting for Twitter feed content')
                    self.logger.info('Please ensure you are logged in to Twitter/X')
                except Exception as e:
                    self.logger.warning(f'Feed check error: {e}')

                finally:
                    browser.close()

        except Exception as e:
            self.logger.error(f'Error checking Twitter: {e}')

        return notifications

    def create_action_file(self, notification: dict) -> Path:
        """
        Create a metadata .md file for the Twitter notification.

        Args:
            notification: Dict with content, keywords, engagement

        Returns:
            Path: Path to the created action file
        """
        try:
            # Determine priority
            priority = self._detect_priority(notification['keywords'])
            category = 'twitter_' + notification.get('type', 'tweet')

            # Generate frontmatter
            frontmatter = self.generate_frontmatter(
                item_type=category,
                received=f'"{notification["timestamp"]}"',
                priority=f'"{priority}"',
                keywords=f'"{", ".join(notification["keywords"])}"',
                likes=str(notification.get('likes', 0)),
                retweets=str(notification.get('retweets', 0)),
                replies=str(notification.get('replies', 0))
            )

            # Create content
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            content = f'''{frontmatter}

# Twitter/X {notification["type"].title()} for Processing

## Tweet Information
- **Received:** {notification["timestamp"]}
- **Priority:** {priority}
- **Likes:** {notification.get("likes", 0)}
- **Retweets:** {notification.get("retweets", 0)}
- **Replies:** {notification.get("replies", 0)}

---

## Tweet Content

{notification["content"]}

---

## Detected Keywords
{", ".join(notification["keywords"])}

---

## Suggested Actions
- [ ] Review tweet content
- [ ] Consider engagement (like/retweet/reply)
- [ ] Identify business opportunities
- [ ] Draft response if needed
- [ ] Archive after processing

---
*Auto-generated by TwitterWatcher*
'''

            # Write action file
            meta_path = self.needs_action / f'TWITTER_{timestamp}.md'
            meta_path.write_text(content, encoding='utf-8')

            # Track processed
            self.mark_processed(timestamp)

            return meta_path

        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise

    def post_tweet(self, content: str, include_hashtags: bool = True) -> bool:
        """
        Post a tweet to Twitter/X.

        Args:
            content: The tweet content (max 280 characters)
            include_hashtags: Whether to add business hashtags

        Returns:
            bool: True if successful
        """
        # Check tweet length
        if len(content) > 280:
            self.logger.error(f'Tweet too long: {len(content)} characters (max 280)')
            return False

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Visible for verification
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                self.logger.info('Navigating to Twitter/X...')
                page.goto('https://twitter.com/home', wait_until='networkidle', timeout=60000)
                time.sleep(3)

                # Click on "What is happening?!" input
                try:
                    # Twitter uses a contenteditable div for the tweet composer
                    composer = page.query_selector('[data-testid="DraftEditor"]')
                    if composer:
                        composer.click()
                        time.sleep(1)
                        composer.fill(content)
                        time.sleep(1)
                        self.logger.info('Tweet content entered')
                    else:
                        # Try alternative selector
                        composer = page.query_selector('[placeholder*="What"]')
                        if composer:
                            composer.click()
                            time.sleep(1)
                            composer.fill(content)
                            self.logger.info('Tweet content entered (alternative method)')
                        else:
                            self.logger.error('Could not find tweet composer')
                            browser.close()
                            return False
                except Exception as e:
                    self.logger.error(f'Error entering tweet content: {e}')
                    browser.close()
                    return False

                # Add hashtags if requested
                if include_hashtags and len(content) < 240:
                    hashtags = " #Business #AI #Automation"
                    if len(content) + len(hashtags) <= 280:
                        try:
                            composer.press('End')
                            composer.type(hashtags)
                            self.logger.info('Hashtags added')
                        except Exception as e:
                            self.logger.warning(f'Could not add hashtags: {e}')

                # Click Post/Tweet button
                try:
                    # Twitter's post button
                    post_button = page.query_selector('[data-testid="tweetButton"]')
                    if post_button:
                        post_button.click()
                        time.sleep(3)
                        self.logger.info('Tweet submitted!')

                        # Wait for confirmation
                        time.sleep(2)

                        # Create success record
                        self._log_tweet(content, success=True)

                        browser.close()
                        return True
                    else:
                        self.logger.error('Could not find Post button')
                        browser.close()
                        return False
                except Exception as e:
                    self.logger.error(f'Error clicking Post button: {e}')
                    browser.close()
                    return False

        except Exception as e:
            self.logger.error(f'Error posting tweet: {e}')
            return False

    def _log_tweet(self, content: str, success: bool = True):
        """Log posted tweet to vault."""
        log_dir = self.vault_path / 'Accounting' / 'Social_Media'
        log_dir.mkdir(parents=True, exist_ok=True)

        log_file = log_dir / f'Twitter_Tweet_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

        log_content = f'''---
type: twitter_tweet
posted: {datetime.now().isoformat()}
status: {"published" if success else "failed"}
---

# Twitter Tweet Log

## Content
{content}

## Result
{"✓ Successfully posted" if success else "✗ Failed to post"}

---
*Logged by TwitterWatcher*
'''
        log_file.write_text(log_content, encoding='utf-8')

    def login(self):
        """
        Interactive login to Twitter/X using Chrome Default profile.
        """
        self.logger.info('Starting Twitter/X login...')
        self.logger.info('Please log in to your Twitter/X account in the browser window.')
        self.logger.info('IMPORTANT: Make sure you are logged to Twitter/X in Chrome before running this.')

        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_path),
                headless=False,  # Visible for login
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox'
                ],
                slow_mo=100
            )

            page = browser.pages[0] if browser.pages else browser.new_page()

            self.logger.info('Opening Twitter/X...')
            try:
                page.goto('https://twitter.com/', timeout=60000, wait_until='domcontentloaded')
                time.sleep(5)

                current_url = page.url
                self.logger.info(f'Current URL: {current_url}')

                if 'login' in current_url.lower() or 'signin' in current_url.lower():
                    self.logger.warning('You are not logged in to Twitter/X in Chrome.')
                    self.logger.info('Please log in at: https://twitter.com/')
                    self.logger.info('Wait for your feed to load, then close the browser.')
                    time.sleep(300)  # Wait 5 minutes for manual login
                else:
                    self.logger.info('You appear to be logged in!')
                    time.sleep(5)
            except Exception as e:
                self.logger.warning(f'Navigation issue: {e}')
            finally:
                browser.close()
                self.logger.info('Browser closed. Session saved in Chrome profile.')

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
        """Detect priority based on keywords."""
        opportunity_keywords = ['hiring', 'looking', 'need', 'opportunity', 'project', 'freelance']

        for kw in keywords:
            if kw in opportunity_keywords:
                return 'high'

        return 'normal'

    def _parse_number(self, text: str) -> int:
        """Parse number from text (e.g., '1.2K' -> 1200)."""
        text = text.strip().lower()

        try:
            if 'k' in text:
                return int(float(text.replace('k', '')) * 1000)
            elif 'm' in text:
                return int(float(text.replace('m', '')) * 1000000)
            else:
                return int(text.replace(',', ''))
        except:
            return 0


def main():
    """
    Main entry point for the Twitter watcher.
    """
    if len(sys.argv) < 2:
        print('Usage: python twitter_watcher.py <vault_path> [session_path] [--login] [--tweet "content"]')
        print('')
        print('Arguments:')
        print('  vault_path     - Path to your Obsidian vault root')
        print('  session_path   - Path to store browser session (optional, uses Chrome Default if omitted)')
        print('  --login        - Interactive login mode')
        print('  --tweet        - Tweet content to post')
        print('')
        print('Examples:')
        print('  # First time login (uses Chrome Default profile)')
        print('  python twitter_watcher.py ./AI_Employee_Vault --login')
        print('')
        print('  # Start watching (uses Chrome Default profile)')
        print('  python twitter_watcher.py ./AI_Employee_Vault')
        print('')
        print('  # Post tweet')
        print('  python twitter_watcher.py ./AI_Employee_Vault --tweet "Excited to announce our new AI Employee service!"')
        sys.exit(1)

    vault_path = sys.argv[1]

    # Check for login flag
    if '--login' in sys.argv:
        session_path = None  # Use Chrome Default profile
        for arg in sys.argv[2:]:
            if not arg.startswith('--'):
                session_path = arg
                break

        watcher = TwitterWatcher(vault_path, session_path)
        watcher.login()
        return

    # Check for tweet flag
    if '--tweet' in sys.argv:
        session_path = None  # Use Chrome Default profile
        tweet_content = ''

        for i, arg in enumerate(sys.argv):
            if arg == '--tweet' and i + 1 < len(sys.argv):
                tweet_content = sys.argv[i + 1]
            elif not arg.startswith('--') and session_path is None:
                session_path = arg

        if not tweet_content:
            print('Error: --tweet requires content')
            sys.exit(1)

        watcher = TwitterWatcher(vault_path, session_path)
        success = watcher.post_tweet(tweet_content)
        sys.exit(0 if success else 1)

    # Parse arguments
    session_path = None
    if len(sys.argv) > 2 and not sys.argv[2].startswith('--'):
        session_path = sys.argv[2]

    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)

    # Create and run watcher
    watcher = TwitterWatcher(vault_path, session_path)
    watcher.run()


if __name__ == '__main__':
    main()
