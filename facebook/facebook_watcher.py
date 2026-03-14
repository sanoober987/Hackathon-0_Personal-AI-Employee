#!/usr/bin/env python3
"""
Facebook Watcher - Monitors Facebook Page for new messages, posts, and engagement.
Creates actionable .md files in AI_Employee_Vault/Needs_Action folder.
"""

import os
import json
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.page import Page
from facebook_business.adobjects.user import User
from facebook_business.exceptions import FacebookRequestError
import redis
import schedule

# Configuration
FACEBOOK_APP_ID = os.getenv('FACEBOOK_APP_ID')
FACEBOOK_APP_SECRET = os.getenv('FACEBOOK_APP_SECRET')
FACEBOOK_PAGE_ID = os.getenv('FACEBOOK_PAGE_ID')
FACEBOOK_ACCESS_TOKEN = os.getenv('FACEBOOK_ACCESS_TOKEN')
FACEBOOK_API_VERSION = os.getenv('FACEBOOK_API_VERSION', 'v18.0')

# Paths
VAULT_PATH = Path(os.getenv('VAULT_PATH', '../AI_Employee_Vault'))
INBOX_PATH = VAULT_PATH / 'Inbox'
NEEDS_ACTION_PATH = VAULT_PATH / 'Needs_Action'
LOGS_PATH = Path(os.getenv('LOGS_PATH', '../logs'))

# Redis configuration
REDIS_HOST = os.getenv('REDIS_HOST', 'redis')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

# Setup logging
LOGS_PATH.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_PATH / 'facebook_watcher.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('facebook_watcher')


class FacebookWatcher:
    def __init__(self):
        self.redis_client = None
        self.last_check = datetime.now()
        self.processed_posts = set()
        self.processed_messages = set()
        
    def connect_redis(self):
        """Connect to Redis for state management."""
        try:
            self.redis_client = redis.Redis(
                host=REDIS_HOST, 
                port=REDIS_PORT, 
                decode_responses=True
            )
            self.redis_client.ping()
            logger.info("Connected to Redis")
            
            # Load processed items from Redis
            saved_posts = self.redis_client.smembers('fb_processed_posts')
            self.processed_posts = set(saved_posts) if saved_posts else set()
            
            saved_messages = self.redis_client.smembers('fb_processed_messages')
            self.processed_messages = set(saved_messages) if saved_messages else set()
            
            logger.info(f"Loaded {len(self.processed_posts)} posts and {len(self.processed_messages)} messages from Redis")
            return True
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            return False
    
    def connect_facebook(self):
        """Initialize Facebook Graph API connection."""
        try:
            FacebookAdsApi.init(
                app_id=FACEBOOK_APP_ID,
                app_secret=FACEBOOK_APP_SECRET,
                access_token=FACEBOOK_ACCESS_TOKEN,
                api_version=FACEBOOK_API_VERSION
            )
            logger.info("Connected to Facebook Graph API")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Facebook: {e}")
            return False
    
    def get_page_info(self):
        """Get basic page information."""
        try:
            page = Page(FACEBOOK_PAGE_ID)
            page.fields(['name', 'followers_count', 'likes'])
            page.remote_read()
            logger.info(f"Page: {page['name']}, Followers: {page.get('followers_count', 'N/A')}")
            return page
        except FacebookRequestError as e:
            logger.error(f"Failed to get page info: {e}")
            return None
    
    def check_new_posts(self):
        """Check for new posts on the page."""
        try:
            page = Page(FACEBOOK_PAGE_ID)
            posts = page.get_feed({
                'fields': 'id,message,created_time,permalink_url,reactions.summary(true),comments.summary(true)',
                'limit': 10
            })
            
            new_posts = []
            for post in posts:
                post_id = post.get('id')
                if post_id and post_id not in self.processed_posts:
                    created_time = post.get('created_time', '')
                    # Only process posts from last 24 hours
                    if created_time:
                        post_time = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
                        if post_time > datetime.now(post_time.tzinfo) - timedelta(hours=24):
                            new_posts.append(post)
                            self.processed_posts.add(post_id)
                            logger.info(f"New post detected: {post_id}")
            
            # Save to Redis
            if self.redis_client:
                self.redis_client.delete('fb_processed_posts')
                if self.processed_posts:
                    self.redis_client.sadd('fb_processed_posts', *self.processed_posts)
            
            return new_posts
            
        except FacebookRequestError as e:
            logger.error(f"Failed to check posts: {e}")
            return []
    
    def check_messages(self):
        """Check for new messages/conversations."""
        try:
            page = Page(FACEBOOK_PAGE_ID)
            conversations = page.get_conversations({
                'fields': 'messages{from,message,created_time,attachments},unread_count',
                'limit': 10
            })
            
            new_messages = []
            for conv in conversations:
                messages = conv.get('messages', {}).get('data', [])
                for msg in messages:
                    msg_id = msg.get('id')
                    if msg_id and msg_id not in self.processed_messages:
                        created_time = msg.get('created_time', '')
                        if created_time:
                            msg_time = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
                            if msg_time > datetime.now(msg_time.tzinfo) - timedelta(hours=24):
                                new_messages.append({
                                    'conversation': conv.get('id'),
                                    **msg
                                })
                                self.processed_messages.add(msg_id)
                                logger.info(f"New message detected: {msg_id}")
            
            # Save to Redis
            if self.redis_client:
                self.redis_client.delete('fb_processed_messages')
                if self.processed_messages:
                    self.redis_client.sadd('fb_processed_messages', *self.processed_messages)
            
            return new_messages
            
        except FacebookRequestError as e:
            logger.error(f"Failed to check messages: {e}")
            return []
    
    def get_page_insights(self):
        """Get page insights for the briefing."""
        try:
            page = Page(FACEBOOK_PAGE_ID)
            insights = page.get_insights({
                'metric': 'page_impressions,page_engagement,page_likes,page_followers',
                'period': 'day'
            })
            return insights
        except FacebookRequestError as e:
            logger.error(f"Failed to get insights: {e}")
            return None
    
    def create_action_file(self, item_type: str, data: dict):
        """Create a .md action file in Needs_Action folder."""
        NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"FACEBOOK_{item_type}_{timestamp}.md"
        filepath = NEEDS_ACTION_PATH / filename
        
        content = f"""---
type: facebook_{item_type}
source: facebook
platform: Facebook Graph API
created: {datetime.now().isoformat()}
status: pending
priority: normal
---

# Facebook {item_type.title()} Alert

## Details
"""
        
        if item_type == 'post':
            content += f"""
- **Post ID:** {data.get('id', 'N/A')}
- **Message:** {data.get('message', 'No message')[:200]}
- **Created:** {data.get('created_time', 'N/A')}
- **Link:** {data.get('permalink_url', 'N/A')}
- **Reactions:** {data.get('reactions', {}).get('summary', {}).get('total_count', 0)}
- **Comments:** {data.get('comments', {}).get('summary', {}).get('total_count', 0)}

## Suggested Actions
- [ ] Review post engagement
- [ ] Respond to comments if needed
- [ ] Update CEO briefing
"""
        
        elif item_type == 'message':
            content += f"""
- **Conversation ID:** {data.get('conversation', 'N/A')}
- **From:** {data.get('from', {}).get('name', 'Unknown')}
- **Message:** {data.get('message', 'No content')}
- **Created:** {data.get('created_time', 'N/A')}
- **Attachments:** {len(data.get('attachments', {}).get('data', []))} file(s)

## Suggested Actions
- [ ] Read full message
- [ ] Draft response
- [ ] Escalate if urgent
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Created action file: {filepath}")
        return filepath
    
    def create_insight_file(self, insights):
        """Create daily insight summary."""
        INBOX_PATH.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f"FACEBOOK_INSIGHTS_{timestamp}.md"
        filepath = INBOX_PATH / filename
        
        content = f"""---
type: facebook_insights
source: facebook
platform: Facebook Graph API
created: {datetime.now().isoformat()}
date: {datetime.now().strftime('%Y-%m-%d')}
---

# Facebook Daily Insights

## Metrics
"""
        
        if insights:
            for insight in insights:
                metric = insight.get('name', 'Unknown')
                values = insight.get('values', [])
                if values:
                    value = values[0].get('value', 'N/A')
                    content += f"- **{metric}:** {value}\n"
        
        content += f"""
## Actions
- [ ] Review in CEO briefing
- [ ] Compare with previous days
- [ ] Note any significant changes
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Created insights file: {filepath}")
        return filepath
    
    def run_check(self):
        """Run a single check cycle."""
        logger.info("Running Facebook check cycle...")
        
        # Check for new posts
        new_posts = self.check_new_posts()
        for post in new_posts:
            self.create_action_file('post', dict(post))
        
        # Check for new messages
        new_messages = self.check_messages()
        for msg in new_messages:
            self.create_action_file('message', msg)
        
        # Get insights (once per day)
        last_insights = self.redis_client.get('fb_last_insights') if self.redis_client else None
        today = datetime.now().strftime('%Y-%m-%d')
        
        if last_insights != today:
            insights = self.get_page_insights()
            if insights:
                self.create_insight_file(insights)
                if self.redis_client:
                    self.redis_client.set('fb_last_insights', today)
        
        logger.info(f"Check complete: {len(new_posts)} posts, {len(new_messages)} messages")
    
    def run(self):
        """Main watcher loop."""
        logger.info("Starting Facebook Watcher...")
        
        # Connect to services
        if not self.connect_facebook():
            logger.error("Failed to connect to Facebook. Exiting.")
            return
        
        if not self.connect_redis():
            logger.warning("Running without Redis - state will not persist")
        
        # Initial check
        page = self.get_page_info()
        if page:
            logger.info(f"Monitoring page: {page.get('name', 'Unknown')}")
        
        # Schedule regular checks
        schedule.every(15).minutes.do(self.run_check)
        schedule.every().day.at("08:00").do(self.get_page_insights)
        
        logger.info("Facebook Watcher started. Checking every 15 minutes...")
        
        # Run initial check
        self.run_check()
        
        # Main loop
        while True:
            schedule.run_pending()
            time.sleep(60)


if __name__ == '__main__':
    watcher = FacebookWatcher()
    watcher.run()
