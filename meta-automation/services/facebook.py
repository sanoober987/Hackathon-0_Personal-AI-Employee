"""Facebook Graph API service for posting and page management."""

import os
from pathlib import Path
from typing import Optional, Dict, Any, List

from core.api_client import MetaAPIClient
from core.auth import MetaAuthManager
from core.errors import MetaAPIError, ErrorParser
from utils.logger import get_logger

logger = get_logger("meta-automation")


class FacebookService:
    """
    Facebook Graph API service for page operations.

    Features:
    - Post text, images, videos to Facebook Pages
    - Get page information
    - Get page insights/analytics
    - Manage scheduled posts
    """

    def __init__(self, auth_manager: Optional[MetaAuthManager] = None):
        """
        Initialize Facebook service.

        Args:
            auth_manager: Auth manager instance (creates new if None)
        """
        self.auth = auth_manager or MetaAuthManager()
        self.client = MetaAPIClient(
            access_token=self.auth.access_token,
            app_secret=self.auth.app_secret,
        )
        self._page_id: Optional[str] = None
        self._page_access_token: Optional[str] = None

    def _get_page_id(self) -> str:
        """Get configured page ID or auto-discover."""
        if self._page_id:
            return self._page_id

        config = self.auth.account_config.load()
        page_id = config.get("facebook_page_id")

        if not page_id:
            # Auto-discover first page
            pages = self.auth.get_user_pages()
            if pages:
                page_id = pages[0]["id"]
                logger.info(f"Auto-selected page: {pages[0]['name']}")

        if not page_id:
            raise MetaAPIError("No Facebook Page configured. Run: cli.py config --auto-discover")

        self._page_id = page_id
        return page_id

    def _get_page_access_token(self) -> str:
        """Get page-specific access token."""
        if self._page_access_token:
            return self._page_access_token

        page_id = self._get_page_id()
        page_info = self.auth.get_page_access_token(page_id)

        self._page_access_token = page_info["page_access_token"]
        self._page_id = page_id

        return self._page_access_token

    def get_page_info(self) -> Dict[str, Any]:
        """
        Get Facebook Page information.

        Returns:
            Page details including name, followers, etc.
        """
        page_id = self._get_page_id()

        data = self.client.get(
            f"/{page_id}",
            params={
                "fields": "id,name,about,category,followers_count,likes,username,website"
            },
        )

        logger.info(f"Page: {data.get('name')} (@{data.get('username', 'N/A')})")
        return data

    def post_text(
        self,
        message: str,
        scheduled_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Post text update to Facebook Page.

        Args:
            message: Text content of the post
            scheduled_time: ISO 8601 datetime for scheduled posting

        Returns:
            Post ID and creation status
        """
        page_id = self._get_page_id()

        data = {"message": message}

        if scheduled_time:
            data["scheduled_publish_time"] = scheduled_time
            data["published"] = "false"
        else:
            data["published"] = "true"

        result = self.client.post(f"/{page_id}/feed", data=data)

        post_id = result.get("id")
        logger.info(f"✓ Posted to Facebook (ID: {post_id})")

        return result

    def post_image(
        self,
        image_path: str,
        caption: str = "",
        scheduled_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Post image to Facebook Page.

        Args:
            image_path: Path to image file
            caption: Image caption
            scheduled_time: ISO 8601 datetime for scheduled posting

        Returns:
            Post ID and creation status
        """
        page_id = self._get_page_id()
        image_path = Path(image_path)

        if not image_path.exists():
            raise MetaAPIError(f"Image not found: {image_path}")

        # Upload photo
        with open(image_path, "rb") as f:
            files = {"source": f}
            data = {
                "caption": caption,
                "published": "false" if scheduled_time else "true",
            }

            if scheduled_time:
                data["scheduled_publish_time"] = scheduled_time

            result = self.client.post(f"/{page_id}/photos", data=data, files=files)

        post_id = result.get("id")
        logger.info(f"✓ Image posted to Facebook (ID: {post_id})")

        return result

    def post_video(
        self,
        video_path: str,
        title: str,
        description: str = "",
        scheduled_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Post video to Facebook Page.

        Args:
            video_path: Path to video file
            title: Video title
            description: Video description
            scheduled_time: ISO 8601 datetime for scheduled posting

        Returns:
            Video ID and creation status
        """
        page_id = self._get_page_id()
        video_path = Path(video_path)

        if not video_path.exists():
            raise MetaAPIError(f"Video not found: {video_path}")

        # Initialize video upload
        data = {
            "title": title,
            "description": description,
            "published": "false" if scheduled_time else "true",
        }

        if scheduled_time:
            data["scheduled_publish_time"] = scheduled_time

        # Start upload session
        result = self.client.post(f"/{page_id}/videos", data=data)

        upload_session_id = result.get("upload_session_id")
        video_id = result.get("id")

        if upload_session_id:
            # Upload video file in chunks (simplified - single chunk here)
            with open(video_path, "rb") as f:
                files = {
                    "video_file_chunk": f,
                    "upload_session_id": (None, upload_session_id),
                    "start_offset": (None, "0"),
                }
                self.client.post(f"/{video_id}", files=files)

        logger.info(f"✓ Video posted to Facebook (ID: {video_id})")

        return result

    def post_link(
        self,
        url: str,
        message: str = "",
        scheduled_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Post link to Facebook Page.

        Args:
            url: URL to share
            message: Optional message with the link
            scheduled_time: ISO 8601 datetime for scheduled posting

        Returns:
            Post ID and creation status
        """
        page_id = self._get_page_id()

        data = {
            "link": url,
            "message": message,
            "published": "true",
        }

        if scheduled_time:
            data["scheduled_publish_time"] = scheduled_time
            data["published"] = "false"

        result = self.client.post(f"/{page_id}/feed", data=data)

        post_id = result.get("id")
        logger.info(f"✓ Link posted to Facebook (ID: {post_id})")

        return result

    def get_insights(
        self,
        days: int = 7,
        metrics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Get Facebook Page insights/analytics.

        Args:
            days: Number of days to fetch
            metrics: List of metrics to fetch (default: common metrics)

        Returns:
            Insights data
        """
        page_id = self._get_page_id()

        if metrics is None:
            metrics = [
                "page_impressions_unique",
                "page_engaged_users",
                "page_post_engagements",
                "page_likes",
                "page_follows",
                "page_views",
                "page_posts_impressions_unique",
            ]

        metrics_str = ",".join(metrics)

        data = self.client.get(
            f"/{page_id}/insights",
            params={
                "metric": metrics_str,
                "period": "day",
                "since": f"{days} days ago",
            },
        )

        # Format insights for easier reading
        formatted = {"page_id": page_id, "metrics": {}}

        for metric_data in data.get("data", []):
            metric_name = metric_data.get("name")
            values = metric_data.get("values", [])
            formatted["metrics"][metric_name] = values

        logger.info(f"✓ Retrieved {len(metrics)} metrics for {days} days")

        return formatted

    def get_posts(
        self,
        limit: int = 10,
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get recent posts from Facebook Page.

        Args:
            limit: Maximum number of posts to fetch
            fields: Fields to retrieve for each post

        Returns:
            List of posts
        """
        page_id = self._get_page_id()

        if fields is None:
            fields = ["id", "message", "created_time", "permalink_url", "likes", "comments"]

        fields_str = ",".join(fields)

        data = self.client.get(
            f"/{page_id}/feed",
            params={
                "fields": fields_str,
                "limit": limit,
            },
        )

        posts = data.get("data", [])
        logger.info(f"✓ Retrieved {len(posts)} posts")

        return posts

    def delete_post(self, post_id: str) -> bool:
        """
        Delete a Facebook post.

        Args:
            post_id: ID of the post to delete

        Returns:
            True if successful
        """
        result = self.client.delete(f"/{post_id}")
        success = result.get("success", False)

        if success:
            logger.info(f"✓ Deleted post {post_id}")

        return success

    def get_scheduled_posts(self) -> List[Dict[str, Any]]:
        """
        Get scheduled (unpublished) posts.

        Returns:
            List of scheduled posts
        """
        page_id = self._get_page_id()

        data = self.client.get(
            f"/{page_id}/scheduled_posts",
            params={
                "fields": "id,message,scheduled_publish_time,created_time",
            },
        )

        posts = data.get("data", [])
        logger.info(f"✓ Found {len(posts)} scheduled post(s)")

        return posts

    def publish_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Publish a scheduled post immediately.

        Args:
            post_id: ID of the scheduled post

        Returns:
            Publication result
        """
        result = self.client.post(f"/{post_id}", data={"published": "true"})
        logger.info(f"✓ Published scheduled post {post_id}")

        return result
