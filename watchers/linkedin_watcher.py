"""
LinkedIn Watcher - Monitors LinkedIn for notifications and enables automated posting.

Uses Playwright for browser automation to:
1. Monitor LinkedIn notifications (likes, comments, connection requests)
2. Post automated business updates to generate sales
3. Track engagement metrics

Usage:
    python linkedin_watcher.py /path/to/vault [session_path] [--login]
    python linkedin_watcher.py /path/to/vault --post "Your post content"

Note: Requires initial login to LinkedIn. Session is persisted for reuse.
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


class LinkedInWatcher(BaseWatcher):
    """
    Watches LinkedIn for notifications and enables automated posting.
    """

    def __init__(self, vault_path: str, session_path: str = None):
        """
        Initialize the LinkedIn watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (or None to use Chrome Default profile)
        """
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes

        # Use Chrome Default profile for persistent login if no session_path provided
        if session_path is None:
            self.session_path = Path(os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\User Data\Default'))
            self.logger.info('Using Chrome Default profile for persistent login')
        else:
            self.session_path = Path(session_path)
            self.session_path.mkdir(parents=True, exist_ok=True)

        # Keywords to monitor for business opportunities
        self.keywords = {
            'opportunity': ['hiring', 'looking', 'need', 'opportunity', 'project'],
            'engagement': ['congratulations', 'thanks', 'great', 'insightful'],
            'business': ['business', 'sales', 'service', 'product', 'company'],
            'job': ['job', 'position', 'role', 'career', 'opening']
        }

        self.processed_notifications = set()
        self.logger.info(f'LinkedIn Watcher initialized')
        self.logger.info(f'Session path: {self.session_path}')

    def check_for_updates(self) -> list:
        """
        Check LinkedIn for new notifications and engagement.

        Returns:
            list: List of notification dicts
        """
        notifications = []

        try:
            with sync_playwright() as p:
                # Launch browser with enhanced anti-detection
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-web-security',
                        '--disable-features=IsolateOrigins,site-per-process',
                        '--disable-site-isolation-trials',
                        '--disable-extensions',
                        '--disable-background-networking',
                        '--disable-default-apps',
                        '--disable-sync',
                        '--no-first-run',
                        '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
                    ],
                    ignore_default_args=['--enable-automation']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Navigate to LinkedIn homepage first
                self.logger.info('Navigating to LinkedIn...')
                try:
                    # Set realistic viewport
                    page.set_viewport_size({'width': 1920, 'height': 1080})

                    # Go to homepage first (not feed) to avoid redirect loops
                    page.goto('https://www.linkedin.com/', wait_until='networkidle', timeout=60000)
                    time.sleep(8)  # Wait for page to stabilize

                    # Check if we're on login page (not authenticated)
                    current_url = page.url
                    self.logger.info(f'Current URL: {current_url}')

                    if 'login' in current_url.lower() or 'checkpoint' in current_url.lower():
                        self.logger.warning('Not logged in. Session may have expired.')
                        self.logger.info('Please run: python test_linkedin_login.py')
                        # Take a screenshot for debugging
                        try:
                            page.screenshot(path='linkedin_login_issue.png')
                            self.logger.info('Screenshot saved: linkedin_login_issue.png')
                        except:
                            pass
                        browser.close()
                        return notifications

                    # Now try to go to feed
                    page.goto('https://www.linkedin.com/feed/', wait_until='networkidle', timeout=60000)
                    time.sleep(10)  # Wait for feed to load
                    self.logger.info('LinkedIn feed loaded successfully')
                except Exception as e:
                    self.logger.warning(f'Navigation issue: {e}')
                    self.logger.info('Please ensure you are logged in to LinkedIn')
                    browser.close()
                    return notifications

                try:
                    # Wait for feed to load - use multiple fallback selectors
                    feed_selectors = [
                        'div.scaffold-finite-scroll__content',
                        'div.scaffold-finite-scroll__content[role="region"]',
                        'main.scaffold-layout__main',
                        '[data-control-name="feed_stream"]',
                        'div.feed-right-rail',
                        'div.update-components-feed',
                        'div#feed',
                        'div[class*="feed"]',
                        'div[class*="update-components"]',
                        'ul[id*="feed"]',
                        'div[role="feed"]',
                    ]

                    found = False
                    for selector in feed_selectors:
                        try:
                            if page.query_selector(selector):
                                self.logger.info(f'LinkedIn feed found using: {selector}')
                                found = True
                                break
                        except:
                            continue

                    if not found:
                        # Fallback: check if we're on feed page and wait longer
                        self.logger.warning('Feed content not found with standard selectors')
                        current_url = page.url
                        self.logger.info(f'Current URL: {current_url}')

                        if 'feed' in current_url.lower() or 'linkedin.com/' in current_url:
                            self.logger.info('On LinkedIn homepage/feed - waiting for dynamic content...')
                            # LinkedIn loads content dynamically - wait longer
                            for i in range(10):  # Wait up to 50 seconds
                                time.sleep(5)
                                # Check for any post-like elements
                                posts = page.query_selector_all('[data-id*="urn:li:activity"]')
                                if posts:
                                    self.logger.info(f'Found {len(posts)} posts after {i*5+5} seconds')
                                    found = True
                                    break
                                shared_posts = page.query_selector_all('div[class*="share"]')
                                if shared_posts:
                                    self.logger.info(f'Found {len(shared_posts)} shared posts after {i*5+5} seconds')
                                    found = True
                                    break

                            if not found:
                                self.logger.warning('No posts found after waiting')
                                # Take screenshot for debugging
                                try:
                                    page.screenshot(path='linkedin_debug.png')
                                    self.logger.info('Debug screenshot saved: linkedin_debug.png')
                                except:
                                    pass
                        else:
                            browser.close()
                            return notifications

                    # Wait for content to load
                    time.sleep(5)

                    # Check for notifications bell
                    try:
                        notification_bell = page.query_selector('[aria-label*="notification"]')
                        if notification_bell:
                            bell_text = notification_bell.inner_text()
                            self.logger.info(f'Notification bell: {bell_text}')
                    except Exception:
                        pass

                    # Get recent posts with engagement
                    posts = page.query_selector_all('[data-id="urn:li:activity:"]')

                    for post in posts[:10]:  # Limit to first 10 posts
                        try:
                            # Extract post content
                            content_elem = post.query_selector('[dir="ltr"]')
                            if not content_elem:
                                continue

                            post_content = content_elem.inner_text()

                            # Check for keywords
                            matched_keywords = self._check_keywords(post_content)

                            if matched_keywords:
                                # Extract engagement info
                                likes = 0
                                comments = 0

                                try:
                                    likes_elem = post.query_selector('[aria-label*="like"]')
                                    if likes_elem:
                                        likes_text = likes_elem.inner_text()
                                        likes = self._parse_number(likes_text)
                                except:
                                    pass

                                try:
                                    comments_elem = post.query_selector('[aria-label*="comment"]')
                                    if comments_elem:
                                        comments_text = comments_elem.inner_text()
                                        comments = self._parse_number(comments_text)
                                except:
                                    pass

                                notifications.append({
                                    'type': 'post',
                                    'content': post_content[:500],  # Limit length
                                    'keywords': matched_keywords,
                                    'likes': likes,
                                    'comments': comments,
                                    'timestamp': datetime.now().isoformat()
                                })
                                self.logger.info(f'Post found with keywords: {matched_keywords}')

                        except Exception as e:
                            self.logger.debug(f'Error processing post: {e}')
                            continue

                except PlaywrightTimeout:
                    self.logger.warning('Timeout waiting for LinkedIn feed content')
                    self.logger.info('Checking if logged in...')
                    # Try to detect if user is logged in by checking for profile icon
                    try:
                        profile_check = page.query_selector('[data-control-name="profile_top_card"]')
                        if profile_check:
                            self.logger.info('User appears to be logged in but feed not loading')
                        else:
                            self.logger.warning('May not be logged in. Run with --login flag.')
                    except:
                        pass
                except Exception as e:
                    self.logger.warning(f'Feed check error: {e}')
                    self.logger.info('Run with --login flag to authenticate')

                finally:
                    browser.close()

        except Exception as e:
            self.logger.error(f'Error checking LinkedIn: {e}')

        return notifications

    def create_action_file(self, notification: dict) -> Path:
        """
        Create a metadata .md file for the LinkedIn notification.

        Args:
            notification: Dict with content, keywords, engagement

        Returns:
            Path: Path to the created action file
        """
        try:
            # Determine priority
            priority = self._detect_priority(notification['keywords'])
            category = 'linkedin_' + notification.get('type', 'post')

            # Generate frontmatter
            frontmatter = self.generate_frontmatter(
                item_type=category,
                received=f'"{notification["timestamp"]}"',
                priority=f'"{priority}"',
                keywords=f'"{", ".join(notification["keywords"])}"',
                likes=str(notification.get('likes', 0)),
                comments=str(notification.get('comments', 0))
            )

            # Create content
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            content = f'''{frontmatter}

# LinkedIn {notification["type"].title()} for Processing

## Post Information
- **Received:** {notification["timestamp"]}
- **Priority:** {priority}
- **Likes:** {notification.get("likes", 0)}
- **Comments:** {notification.get("comments", 0)}

---

## Post Content

{notification["content"]}

---

## Detected Keywords
{", ".join(notification["keywords"])}

---

## Suggested Actions
- [ ] Review post content
- [ ] Consider engagement (like/comment)
- [ ] Identify business opportunities
- [ ] Draft response if needed
- [ ] Archive after processing

---
*Auto-generated by LinkedInWatcher*
'''

            # Write action file
            meta_path = self.needs_action / f'LINKEDIN_{timestamp}.md'
            meta_path.write_text(content, encoding='utf-8')

            # Track processed
            self.mark_processed(timestamp)

            return meta_path

        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise

    def post_update(self, content: str, include_hashtags: bool = True):
        """
        Post an update to LinkedIn.

        Args:
            content: The post content
            include_hashtags: Whether to add business hashtags
        """
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Visible for verification
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                self.logger.info('Navigating to LinkedIn...')
                page.goto('https://www.linkedin.com/feed/', wait_until='networkidle', timeout=60000)
                time.sleep(3)

                # Click on "Start a post"
                try:
                    start_post = page.query_selector('[aria-label="Start a post"]')
                    if start_post:
                        start_post.click()
                        time.sleep(2)
                        self.logger.info('Post dialog opened')
                    else:
                        # Try alternative selector
                        start_post = page.query_selector('button:has-text("Start a post")')
                        if start_post:
                            start_post.click()
                            time.sleep(2)
                except Exception as e:
                    self.logger.error(f'Could not open post dialog: {e}')
                    browser.close()
                    return False

                # Find the text input and type content
                try:
                    # LinkedIn uses a div with contenteditable
                    text_input = page.query_selector('div[contenteditable="true"]')
                    if text_input:
                        text_input.fill(content)
                        time.sleep(1)
                        self.logger.info('Post content entered')
                    else:
                        self.logger.error('Could not find text input')
                        browser.close()
                        return False
                except Exception as e:
                    self.logger.error(f'Error entering post content: {e}')
                    browser.close()
                    return False

                # Add hashtags if requested
                if include_hashtags:
                    hashtags = " #Business #AI #Automation #DigitalTransformation"
                    try:
                        text_input = page.query_selector('div[contenteditable="true"]')
                        if text_input:
                            text_input.press('End')
                            text_input.type(hashtags)
                            self.logger.info('Hashtags added')
                    except Exception as e:
                        self.logger.warning(f'Could not add hashtags: {e}')

                # Click Post button
                try:
                    post_button = page.query_selector('button:has-text("Post")')
                    if post_button:
                        post_button.click()
                        time.sleep(3)
                        self.logger.info('Post submitted!')
                        
                        # Wait for confirmation
                        time.sleep(2)
                        
                        # Create success record
                        self._log_post(content, success=True)
                        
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
            self.logger.error(f'Error posting to LinkedIn: {e}')
            return False

    def _log_post(self, content: str, success: bool = True):
        """Log posted content to vault."""
        log_dir = self.vault_path / 'Accounting' / 'Social_Media'
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f'LinkedIn_Post_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        log_content = f'''---
type: linkedin_post
posted: {datetime.now().isoformat()}
status: {"published" if success else "failed"}
---

# LinkedIn Post Log

## Content
{content}

## Result
{"✓ Successfully posted" if success else "✗ Failed to post"}

---
*Logged by LinkedInWatcher*
'''
        log_file.write_text(log_content, encoding='utf-8')

    def login(self):
        """
        Interactive login to LinkedIn using Chrome Default profile.
        """
        self.logger.info('Starting LinkedIn login...')
        self.logger.info('Please log in to your LinkedIn account in the browser window.')
        self.logger.info('Your Chrome Default profile will be used (where you are already logged in).')
        self.logger.info('IMPORTANT: Make sure you are logged to LinkedIn in Chrome before running this.')

        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(self.session_path),
                headless=False,  # Visible for login
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process'
                ],
                slow_mo=100
            )

            page = browser.pages[0] if browser.pages else browser.new_page()

            self.logger.info('Opening LinkedIn...')
            try:
                page.goto('https://www.linkedin.com/', timeout=60000, wait_until='domcontentloaded')
                time.sleep(5)

                current_url = page.url
                self.logger.info(f'Current URL: {current_url}')

                if 'login' in current_url.lower():
                    self.logger.warning('You are not logged in to LinkedIn in Chrome.')
                    self.logger.info('Please log in at: https://www.linkedin.com/')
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
        opportunity_keywords = ['hiring', 'looking', 'need', 'opportunity', 'project']
        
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
    Main entry point for the LinkedIn watcher.
    """
    if len(sys.argv) < 2:
        print('Usage: python linkedin_watcher.py <vault_path> [session_path] [--login] [--post "content"]')
        print('')
        print('Arguments:')
        print('  vault_path     - Path to your Obsidian vault root')
        print('  session_path   - Path to store browser session (optional, uses Chrome Default if omitted)')
        print('  --login        - Interactive login mode')
        print('  --post         - Post content to LinkedIn')
        print('')
        print('Examples:')
        print('  # First time login (uses Chrome Default profile)')
        print('  python linkedin_watcher.py ./AI_Employee_Vault --login')
        print('')
        print('  # Start watching (uses Chrome Default profile)')
        print('  python linkedin_watcher.py ./AI_Employee_Vault')
        print('')
        print('  # Post update')
        print('  python linkedin_watcher.py ./AI_Employee_Vault --post "Excited to announce our new AI Employee service!"')
        sys.exit(1)

    vault_path = sys.argv[1]

    # Check for login flag
    if '--login' in sys.argv:
        session_path = None  # Use Chrome Default profile
        for arg in sys.argv[2:]:
            if not arg.startswith('--'):
                session_path = arg
                break

        watcher = LinkedInWatcher(vault_path, session_path)
        watcher.login()
        return

    # Check for post flag
    if '--post' in sys.argv:
        session_path = None  # Use Chrome Default profile
        post_content = ''

        for i, arg in enumerate(sys.argv):
            if arg == '--post' and i + 1 < len(sys.argv):
                post_content = sys.argv[i + 1]
            elif not arg.startswith('--') and arg != vault_path:
                session_path = arg

        if not post_content:
            print('Error: --post requires content')
            sys.exit(1)

        watcher = LinkedInWatcher(vault_path, session_path)
        success = watcher.post_update(post_content)

        if success:
            print('✓ Post published successfully!')
        else:
            print('✗ Failed to publish post')
        return

    # Parse arguments - use None for Chrome Default profile
    session_path = None
    if len(sys.argv) > 2 and not sys.argv[2].startswith('--'):
        session_path = sys.argv[2]

    # Validate vault path
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)

    # Create and run watcher
    watcher = LinkedInWatcher(vault_path, session_path)
    watcher.run()


if __name__ == '__main__':
    main()
