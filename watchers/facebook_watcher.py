"""
Facebook Watcher - Monitors Facebook Page using Graph API.

This watcher uses the official Facebook Graph API to:
- Monitor page notifications
- Track post engagement (likes, comments, shares)
- Check for new messages
- Get page insights

Usage:
    python watchers/facebook_watcher.py AI_Employee_Vault
"""

import os
import sys
import json
import logging
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

from base_watcher import BaseWatcher

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('FacebookWatcher')


class FacebookAPIClient:
    """Client for Facebook Graph API."""
    
    def __init__(self):
        self.app_id = os.getenv('FACEBOOK_APP_ID')
        self.app_secret = os.getenv('FACEBOOK_APP_SECRET')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID')
        self.access_token = os.getenv('FACEBOOK_ACCESS_TOKEN')
        self.api_version = os.getenv('FACEBOOK_API_VERSION', 'v18.0')
        
        if not self.access_token or not self.page_id:
            logger.warning("Facebook credentials not configured. Check .env file.")
        
        self.base_url = f"https://graph.facebook.com/{self.api_version}"
    
    def _make_request(self, endpoint: str, params: dict = None) -> dict:
        """Make API request to Facebook Graph API."""
        if params is None:
            params = {}
        
        params['access_token'] = self.access_token
        
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        url = f"{self.base_url}/{endpoint}?{query_string}"
        
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'AI-Employee-FTE')
            
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            logger.error(f"Facebook API HTTP Error {e.code}: {error_body}")
            raise
        except Exception as e:
            logger.error(f"Facebook API request failed: {e}")
            raise
    
    def get_page_info(self) -> dict:
        """Get Facebook Page information."""
        return self._make_request(self.page_id, {
            'fields': 'id,name,followers_count,likes,about,website'
        })
    
    def get_recent_posts(self, limit: int = 5) -> list:
        """Get recent posts from Page."""
        result = self._make_request(f"{self.page_id}/posts", {
            'fields': 'id,message,created_time,likes.summary(true),comments.summary(true),shares',
            'limit': str(limit)
        })
        return result.get('data', [])
    
    def get_page_insights(self) -> dict:
        """Get page insights/metrics."""
        # Get insights for last 7 days
        since = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        until = datetime.now().strftime('%Y-%m-%d')
        
        return self._make_request(f"{self.page_id}/insights", {
            'metric': 'page_impressions_unique,page_engaged_users,page_post_engagements,page_likes',
            'since': since,
            'until': until,
            'period': 'day'
        })
    
    def get_unread_messages(self) -> list:
        """Get unread messages from Page inbox."""
        result = self._make_request(f"{self.page_id}/conversations", {
            'fields': 'messages,unread_count',
            'filter': 'unread'
        })
        return result.get('data', [])
    
    def create_post(self, message: str, link: str = None) -> dict:
        """Create a new post on the Page."""
        params = {
            'message': message
        }
        
        if link:
            params['link'] = link
        
        result = self._make_request(f"{self.page_id}/feed", params)
        return result
    
    def get_engagement_summary(self, days: int = 7) -> dict:
        """Get engagement summary for the page."""
        posts = self.get_recent_posts(limit=20)
        
        total_likes = 0
        total_comments = 0
        total_shares = 0
        
        for post in posts:
            # Parse created_time to check if within date range
            try:
                created = datetime.fromisoformat(post.get('created_time', '').replace('Z', '+00:00'))
                if datetime.now(created.tzinfo) - created > timedelta(days=days):
                    continue
            except:
                pass
            
            likes = post.get('likes', {}).get('summary', {}).get('total_count', 0)
            comments = post.get('comments', {}).get('summary', {}).get('total_count', 0)
            shares = post.get('shares', {}).get('count', 0)
            
            total_likes += likes
            total_comments += comments
            total_shares += shares
        
        return {
            'period_days': days,
            'posts_count': len(posts),
            'total_likes': total_likes,
            'total_comments': total_comments,
            'total_shares': total_shares,
            'total_engagement': total_likes + total_comments + total_shares
        }


class FacebookWatcher(BaseWatcher):
    """
    Watches Facebook Page for new activity and creates action files.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 300):
        """
        Initialize the Facebook watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Check interval in seconds (default: 5 minutes)
        """
        super().__init__(vault_path, check_interval)
        self.client = FacebookAPIClient()
        self.last_check = datetime.now()
        self.processed_post_ids = set()
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'order', 'buy', 'purchase', 'help']
    
    def check_for_updates(self) -> list:
        """Check Facebook for new activity."""
        items = []
        
        if not self.client.access_token or not self.client.page_id:
            logger.warning("Facebook API not configured. Skipping check.")
            return items
        
        try:
            # Get page info
            page_info = self.client.get_page_info()
            logger.info(f"Connected to Facebook Page: {page_info.get('name', 'Unknown')}")
            
            # Check for new posts
            posts = self.client.get_recent_posts(limit=10)
            new_posts = [p for p in posts if p['id'] not in self.processed_post_ids]
            
            for post in new_posts:
                items.append({
                    'type': 'new_post',
                    'post': post,
                    'timestamp': post.get('created_time', datetime.now().isoformat())
                })
                self.processed_post_ids.add(post['id'])
            
            # Check engagement
            engagement = self.client.get_engagement_summary(days=1)
            if engagement['total_engagement'] > 0:
                items.append({
                    'type': 'engagement_summary',
                    'data': engagement,
                    'timestamp': datetime.now().isoformat()
                })
            
            # Check for unread messages
            messages = self.client.get_unread_messages()
            if messages:
                items.append({
                    'type': 'new_messages',
                    'count': len(messages),
                    'messages': messages,
                    'timestamp': datetime.now().isoformat()
                })
            
            # Get page insights
            try:
                insights = self.client.get_page_insights()
                if insights.get('data'):
                    items.append({
                        'type': 'page_insights',
                        'data': insights,
                        'timestamp': datetime.now().isoformat()
                    })
            except Exception as e:
                logger.debug(f"Could not get insights: {e}")
            
        except Exception as e:
            logger.error(f"Error checking Facebook: {e}")
        
        return items
    
    def create_action_file(self, item) -> Path:
        """Create a markdown action file for the item."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if item['type'] == 'new_post':
            post = item['post']
            filename = f"FACEBOOK_POST_{post['id'].split('_')[-1]}_{timestamp}.md"
            
            content = f"""---
type: facebook_post
source: facebook
post_id: {post['id']}
received: {item['timestamp']}
priority: normal
status: pending
---

# Facebook Post Activity

**Post ID:** {post['id']}  
**Created:** {post.get('created_time', 'Unknown')}

## Content
{post.get('message', '[No text content]')}

## Engagement
- **Likes:** {post.get('likes', {}).get('summary', {}).get('total_count', 0)}
- **Comments:** {post.get('comments', {}).get('summary', {}).get('total_count', 0)}
- **Shares:** {post.get('shares', {}).get('count', 0)}

## Suggested Actions
- [ ] Review post engagement
- [ ] Respond to comments
- [ ] Analyze performance

---
*Generated by Facebook Watcher (Graph API)*
"""
        
        elif item['type'] == 'engagement_summary':
            data = item['data']
            filename = f"FACEBOOK_ENGAGEMENT_{timestamp}.md"
            
            content = f"""---
type: facebook_engagement
source: facebook
received: {item['timestamp']}
priority: low
status: pending
---

# Facebook Engagement Summary

**Period:** Last {data['period_days']} days

## Metrics
- **Posts:** {data['posts_count']}
- **Total Likes:** {data['total_likes']}
- **Total Comments:** {data['total_comments']}
- **Total Shares:** {data['total_shares']}
- **Total Engagement:** {data['total_engagement']}

## Suggested Actions
- [ ] Review engagement trends
- [ ] Plan content strategy
- [ ] Respond to recent comments

---
*Generated by Facebook Watcher (Graph API)*
"""
        
        elif item['type'] == 'new_messages':
            filename = f"FACEBOOK_MESSAGES_{timestamp}.md"
            
            content = f"""---
type: facebook_messages
source: facebook
received: {item['timestamp']}
priority: high
status: pending
---

# Facebook Messages

**Unread Messages:** {item['count']}

## Suggested Actions
- [ ] Review and respond to messages
- [ ] Check Facebook Page inbox
- [ ] Address customer inquiries

---
*Generated by Facebook Watcher (Graph API)*
"""
        
        elif item['type'] == 'page_insights':
            filename = f"FACEBOOK_INSIGHTS_{timestamp}.md"
            
            # Extract key metrics
            insights_data = item['data'].get('data', [])
            metrics_summary = []
            for metric in insights_data:
                name = metric.get('name', 'unknown')
                values = metric.get('values', [])
                if values:
                    latest = values[-1].get('value', 0)
                    metrics_summary.append(f"- **{name}:** {latest}")
            
            content = f"""---
type: facebook_insights
source: facebook
received: {item['timestamp']}
priority: low
status: pending
---

# Facebook Page Insights

## Key Metrics
{chr(10).join(metrics_summary) if metrics_summary else 'No data available'}

## Suggested Actions
- [ ] Review page performance
- [ ] Analyze audience growth
- [ ] Optimize content strategy

---
*Generated by Facebook Watcher (Graph API)*
"""
        
        else:
            filename = f"FACEBOOK_ACTIVITY_{timestamp}.md"
            content = f"""---
type: facebook_activity
source: facebook
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# Facebook Activity

New activity detected on Facebook Page.

## Suggested Actions
- [ ] Review Facebook Page
- [ ] Check for new posts/comments
- [ ] Engage with audience

---
*Generated by Facebook Watcher (Graph API)*
"""
        
        filepath = self.needs_action / filename
        filepath.write_text(content, encoding='utf-8')
        logger.info(f"Created action file: {filepath}")
        return filepath
    
    def post_to_page(self, message: str, link: str = None) -> dict:
        """
        Post a message to Facebook Page.
        
        Args:
            message: The message to post
            link: Optional link to include
        
        Returns:
            API response with post ID
        """
        logger.info(f"Posting to Facebook: {message[:50]}...")
        
        try:
            result = self.client.create_post(message, link)
            logger.info(f"Post created successfully: {result.get('id')}")
            return {
                'success': True,
                'post_id': result.get('id'),
                'message': 'Post created on Facebook'
            }
        except Exception as e:
            logger.error(f"Failed to post to Facebook: {e}")
            return {
                'success': False,
                'error': str(e)
            }


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python facebook_watcher.py <vault_path>")
        print("Example: python facebook_watcher.py AI_Employee_Vault")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    
    # Check if configured
    if not os.getenv('FACEBOOK_ACCESS_TOKEN'):
        print("\n⚠️  Facebook API not configured!")
        print("\nSetup Instructions:")
        print("1. Copy .env.example to .env")
        print("2. Get Facebook App credentials from developers.facebook.com")
        print("3. Add to .env:")
        print("   FACEBOOK_APP_ID=your_app_id")
        print("   FACEBOOK_APP_SECRET=your_app_secret")
        print("   FACEBOOK_PAGE_ID=your_page_id")
        print("   FACEBOOK_ACCESS_TOKEN=your_access_token")
        print("\nSee: facebook/SETUP.md for detailed instructions\n")
        sys.exit(1)
    
    watcher = FacebookWatcher(vault_path)
    
    logger.info(f"Starting Facebook Watcher (Graph API)")
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Check interval: {watcher.check_interval}s")
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Facebook Watcher stopped by user")


if __name__ == '__main__':
    main()
