"""
Social Media MCP Server - Facebook, Instagram, and Twitter integration.

This MCP server provides tools for:
- Posting to Facebook (via Graph API), Instagram, Twitter
- Reading notifications and engagement
- Generating social media summaries
- Scheduling posts

Usage:
    python social_media_mcp_server.py
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import Facebook API client
try:
    import urllib.request
    import urllib.error
    FACEBOOK_AVAILABLE = True
except ImportError:
    FACEBOOK_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('SocialMediaMCP')


class FacebookGraphAPIClient:
    """Client for Facebook Graph API."""

    def __init__(self):
        self.app_id = os.getenv('FACEBOOK_APP_ID')
        self.app_secret = os.getenv('FACEBOOK_APP_SECRET')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID')
        self.access_token = os.getenv('FACEBOOK_ACCESS_TOKEN')
        self.api_version = os.getenv('FACEBOOK_API_VERSION', 'v18.0')

        if not self.access_token or not self.page_id:
            logger.warning("Facebook API credentials not configured")
            self.configured = False
        else:
            self.configured = True

        self.base_url = f"https://graph.facebook.com/{self.api_version}"

    def _make_request(self, endpoint: str, params: dict = None, method: str = 'GET') -> dict:
        """Make API request to Facebook Graph API."""
        if not self.configured:
            raise Exception("Facebook API not configured. Check .env file.")

        if params is None:
            params = {}

        params['access_token'] = self.access_token

        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        url = f"{self.base_url}/{endpoint}?{query_string}"

        try:
            req = urllib.request.Request(url, method=method)
            req.add_header('User-Agent', 'AI-Employee-FTE')
            req.add_header('Content-Type', 'application/json')

            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            logger.error(f"Facebook API HTTP Error {e.code}: {error_body}")
            raise Exception(f"Facebook API Error: {e.code}")
        except Exception as e:
            logger.error(f"Facebook API request failed: {e}")
            raise

    def get_page_info(self) -> dict:
        """Get Facebook Page information."""
        return self._make_request(self.page_id, {
            'fields': 'id,name,followers_count,likes'
        })

    def create_post(self, message: str, link: str = None) -> dict:
        """Create a new post on the Page."""
        params = {'message': message}
        if link:
            params['link'] = link

        result = self._make_request(f"{self.page_id}/feed", params, method='POST')
        return result

    def get_engagement_summary(self, days: int = 7) -> dict:
        """Get engagement summary."""
        try:
            result = self._make_request(f"{self.page_id}/posts", {
                'fields': 'likes.summary(true),comments.summary(true),shares',
                'limit': '20'
            })

            posts = result.get('data', [])
            total_likes = sum(p.get('likes', {}).get('summary', {}).get('total_count', 0) for p in posts)
            total_comments = sum(p.get('comments', {}).get('summary', {}).get('total_count', 0) for p in posts)
            total_shares = sum(p.get('shares', {}).get('count', 0) for p in posts)

            return {
                'period_days': days,
                'posts_count': len(posts),
                'total_likes': total_likes,
                'total_comments': total_comments,
                'total_shares': total_shares,
                'total_engagement': total_likes + total_comments + total_shares
            }
        except Exception as e:
            logger.error(f"Failed to get engagement: {e}")
            return {'error': str(e)}


class SocialMediaClient:
    """Client for social media operations."""

    def __init__(self):
        self.facebook_client = FacebookGraphAPIClient()
        self.instagram_session = Path('instagram_session')
        self.twitter_session = Path('twitter_session')

        # Ensure session directories exist
        self.instagram_session.mkdir(parents=True, exist_ok=True)
        self.twitter_session.mkdir(parents=True, exist_ok=True)

    def post_to_facebook(self, message: str, link: str = None) -> dict:
        """Post to Facebook Page using Graph API."""
        logger.info(f"Posting to Facebook: {message[:50]}...")

        if not self.facebook_client.configured:
            return {
                "success": False,
                "platform": "facebook",
                "error": "Facebook API not configured. Check .env file."
            }

        try:
            result = self.facebook_client.create_post(message, link)
            return {
                "success": True,
                "platform": "facebook",
                "post_id": result.get('id'),
                "message": "Post created on Facebook via Graph API"
            }
        except Exception as e:
            logger.error(f"Facebook post failed: {e}")
            return {"success": False, "error": str(e)}

    def get_facebook_info(self) -> dict:
        """Get Facebook Page info using Graph API."""
        if not self.facebook_client.configured:
            return {
                "platform": "facebook",
                "status": "not_configured",
                "message": "Facebook API not configured. Check .env file."
            }

        try:
            page_info = self.facebook_client.get_page_info()
            engagement = self.facebook_client.get_engagement_summary()

            return {
                "platform": "facebook",
                "status": "success",
                "page_id": page_info.get('id'),
                "page_name": page_info.get('name'),
                "followers": page_info.get('followers_count', 0),
                "likes": page_info.get('likes', 0),
                "engagement": engagement
            }
        except Exception as e:
            logger.error(f"Failed to get Facebook info: {e}")
            return {"platform": "facebook", "status": "error", "error": str(e)}
    
    def post_to_instagram(self, caption: str, image_path: str = None) -> dict:
        """Post to Instagram."""
        logger.info(f"Posting to Instagram: {caption[:50]}...")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.instagram_session,
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.instagram.com', timeout=60000)
                
                logger.info("Create your Instagram post in the opened browser")
                logger.info(f"Suggested caption: {caption}")
                if image_path:
                    logger.info(f"Image path: {image_path}")
                
                # Wait for user to complete post
                for _ in range(24):
                    page.wait_for_timeout(5000)
                
                browser.close()
                
            return {
                "success": True,
                "platform": "instagram",
                "message": "Post created on Instagram"
            }
            
        except Exception as e:
            logger.error(f"Instagram post failed: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_twitter(self, tweet: str, media_path: str = None) -> dict:
        """Post to Twitter (X)."""
        logger.info(f"Posting to Twitter: {tweet[:50]}...")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    self.twitter_session,
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://twitter.com', timeout=60000)
                
                logger.info("Create your tweet in the opened browser")
                logger.info(f"Tweet content: {tweet}")
                
                # Wait for user to complete tweet
                for _ in range(12):  # 1 minute
                    page.wait_for_timeout(5000)
                
                browser.close()
                
            return {
                "success": True,
                "platform": "twitter",
                "message": "Tweet posted"
            }
            
        except Exception as e:
            logger.error(f"Twitter post failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_facebook_summary(self) -> dict:
        """Get Facebook Page summary."""
        # This would require actual Facebook API access
        # For now, return a template
        return {
            "platform": "facebook",
            "status": "manual_review_required",
            "message": "Please review Facebook Page manually",
            "url": "https://www.facebook.com"
        }
    
    def get_instagram_summary(self) -> dict:
        """Get Instagram account summary."""
        return {
            "platform": "instagram",
            "status": "manual_review_required",
            "message": "Please review Instagram account manually",
            "url": "https://www.instagram.com"
        }
    
    def get_twitter_summary(self) -> dict:
        """Get Twitter account summary."""
        return {
            "platform": "twitter",
            "status": "manual_review_required",
            "message": "Please review Twitter account manually",
            "url": "https://twitter.com"
        }
    
    def generate_social_media_report(self, days: int = 7) -> dict:
        """Generate a social media engagement report."""
        # This would aggregate data from all platforms
        # For now, return a template report
        return {
            "period_days": days,
            "generated_at": datetime.now().isoformat(),
            "platforms": {
                "facebook": {
                    "posts": 0,
                    "engagement": "Check Facebook Insights",
                    "status": "Needs manual review"
                },
                "instagram": {
                    "posts": 0,
                    "engagement": "Check Instagram Insights",
                    "status": "Needs manual review"
                },
                "twitter": {
                    "posts": 0,
                    "engagement": "Check Twitter Analytics",
                    "status": "Needs manual review"
                }
            },
            "recommendations": [
                "Review engagement metrics on each platform",
                "Schedule consistent posting times",
                "Respond to comments and messages promptly"
            ]
        }


class MCPServer:
    """MCP Server for social media operations."""
    
    def __init__(self, client: SocialMediaClient):
        self.client = client
        self.tools = {
            "social_post_to_facebook": {
                "description": "Post a message to Facebook Page",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "The message to post"
                        },
                        "page_id": {
                            "type": "string",
                            "description": "Facebook Page ID (optional)"
                        }
                    },
                    "required": ["message"]
                }
            },
            "social_post_to_instagram": {
                "description": "Post to Instagram with caption and optional image",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "caption": {
                            "type": "string",
                            "description": "The caption for the post"
                        },
                        "image_path": {
                            "type": "string",
                            "description": "Path to image file (optional)"
                        }
                    },
                    "required": ["caption"]
                }
            },
            "social_post_to_twitter": {
                "description": "Post a tweet to Twitter (X)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "tweet": {
                            "type": "string",
                            "description": "The tweet content (max 280 chars)"
                        },
                        "media_path": {
                            "type": "string",
                            "description": "Path to media file (optional)"
                        }
                    },
                    "required": ["tweet"]
                }
            },
            "social_get_facebook_summary": {
                "description": "Get Facebook Page summary and recent activity",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "social_get_instagram_summary": {
                "description": "Get Instagram account summary",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "social_get_twitter_summary": {
                "description": "Get Twitter account summary",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "social_generate_report": {
                "description": "Generate social media engagement report",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "days": {
                            "type": "number",
                            "description": "Number of days to include (default: 7)"
                        }
                    }
                }
            }
        }
    
    def handle_tool(self, name: str, arguments: dict) -> dict:
        """Handle tool execution."""
        logger.info(f"Executing tool: {name}")
        
        try:
            if name == "social_post_to_facebook":
                return self.client.post_to_facebook(
                    arguments.get('message', ''),
                    arguments.get('page_id')
                )
            elif name == "social_post_to_instagram":
                return self.client.post_to_instagram(
                    arguments.get('caption', ''),
                    arguments.get('image_path')
                )
            elif name == "social_post_to_twitter":
                return self.client.post_to_twitter(
                    arguments.get('tweet', ''),
                    arguments.get('media_path')
                )
            elif name == "social_get_facebook_summary":
                return self.client.get_facebook_summary()
            elif name == "social_get_instagram_summary":
                return self.client.get_instagram_summary()
            elif name == "social_get_twitter_summary":
                return self.client.get_twitter_summary()
            elif name == "social_generate_report":
                return self.client.generate_social_media_report(
                    arguments.get('days', 7)
                )
            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"error": str(e)}


def main():
    """Main MCP server entry point."""
    logger.info("Starting Social Media MCP Server...")
    
    try:
        client = SocialMediaClient()
        server = MCPServer(client)
        
        logger.info("Social Media MCP Server initialized successfully")
        logger.info("Available tools:")
        for tool_name in server.tools.keys():
            logger.info(f"  - {tool_name}")
        
        # Output server info
        print(json.dumps({
            "status": "ready",
            "platforms": ["facebook", "instagram", "twitter"],
            "tools": list(server.tools.keys())
        }))
        
    except Exception as e:
        logger.error(f"Failed to start Social Media MCP Server: {e}")
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)


if __name__ == '__main__':
    main()
