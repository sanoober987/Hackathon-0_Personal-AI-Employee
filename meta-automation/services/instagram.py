"""Instagram Graph API service for posting and account management."""

import time
from pathlib import Path
from typing import Optional, Dict, Any, List

from core.api_client import MetaAPIClient
from core.auth import MetaAuthManager
from core.errors import (
    MetaAPIError,
    InstagramNotConnectedError,
    MediaUploadError,
)
from utils.logger import get_logger

logger = get_logger("meta-automation")


class InstagramService:
    """
    Instagram Graph API service for Business accounts.

    Features:
    - Post images, reels, carousels to Instagram
    - Get account information
    - Get Instagram insights/analytics
    - Manage media library
    """

    # Supported media types
    MEDIA_TYPE_IMAGE = "IMAGE"
    MEDIA_TYPE_VIDEO = "VIDEO"  # For reels
    MEDIA_TYPE_CAROUSEL = "CAROUSEL"

    def __init__(self, auth_manager: Optional[MetaAuthManager] = None):
        """
        Initialize Instagram service.

        Args:
            auth_manager: Auth manager instance (creates new if None)
        """
        self.auth = auth_manager or MetaAuthManager()
        self.client = MetaAPIClient(
            access_token=self.auth.access_token,
            app_secret=self.auth.app_secret,
        )
        self._account_id: Optional[str] = None
        self._page_id: Optional[str] = None

    def _get_page_id(self) -> str:
        """Get configured Facebook Page ID."""
        if self._page_id:
            return self._page_id

        config = self.auth.account_config.load()
        page_id = config.get("facebook_page_id")

        if not page_id:
            pages = self.auth.get_user_pages()
            if pages:
                page_id = pages[0]["id"]

        if not page_id:
            raise MetaAPIError("No Facebook Page configured")

        self._page_id = page_id
        return page_id

    def _get_instagram_account_id(self) -> str:
        """
        Get Instagram Business Account ID.

        Auto-discovers the Instagram account connected to the Facebook Page.
        """
        if self._account_id:
            return self._account_id

        config = self.auth.account_config.load()
        account_id = config.get("instagram_account_id")

        if account_id:
            self._account_id = account_id
            return account_id

        # Auto-discover from connected page
        page_id = self._get_page_id()

        data = self.client.get(
            f"/{page_id}",
            params={"fields": "instagram_business_account"},
        )

        ig_account = data.get("instagram_business_account")

        if not ig_account:
            raise InstagramNotConnectedError(
                "No Instagram Business Account connected to this Facebook Page. "
                "Please connect them in Facebook Page Settings > Instagram."
            )

        account_id = ig_account.get("id")
        self._account_id = account_id

        # Save to config
        self.auth.account_config.update(instagram_account_id=account_id)

        logger.info(f"✓ Connected Instagram Account: {account_id}")

        return account_id

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get Instagram Business Account information.

        Returns:
            Account details including username, followers, etc.
        """
        account_id = self._get_instagram_account_id()

        data = self.client.get(
            f"/{account_id}",
            params={
                "fields": "id,username,name,profile_picture_url,biography,"
                "followers_count,follows_count,media_count,website"
            },
        )

        logger.info(f"Instagram: @{data.get('username')} ({data.get('name', '')})")

        return data

    def post_image(
        self,
        image_path: str,
        caption: str = "",
        is_carousel_item: bool = False,
    ) -> Dict[str, Any]:
        """
        Post image to Instagram.

        Args:
            image_path: Path to image file (JPG or PNG)
            caption: Image caption (can include hashtags)
            is_carousel_item: Whether this is part of a carousel

        Returns:
            Media creation result with ID
        """
        account_id = self._get_instagram_account_id()
        image_path = Path(image_path)

        if not image_path.exists():
            raise MediaUploadError(f"Image not found: {image_path}")

        # Validate image format
        valid_extensions = {".jpg", ".jpeg", ".png"}
        if image_path.suffix.lower() not in valid_extensions:
            raise MediaUploadError(
                f"Invalid image format. Must be one of: {valid_extensions}"
            )

        # Step 1: Create media container
        image_url = self._upload_media_file(image_path)

        container_data = {
            "image_url": image_url,
            "caption": caption,
            "media_type": self.MEDIA_TYPE_IMAGE,
        }

        if is_carousel_item:
            container_data["is_carousel_item"] = "true"

        logger.debug("Creating media container...")
        container_result = self.client.post(
            f"/{account_id}/media",
            data=container_data,
        )

        container_id = container_result.get("id")

        if not container_id:
            raise MediaUploadError("Failed to create media container")

        # Step 2: Publish the media
        return self._publish_media(container_id)

    def post_reel(
        self,
        video_path: str,
        caption: str = "",
        thumb_offset: int = 0,
    ) -> Dict[str, Any]:
        """
        Post video/reel to Instagram.

        Args:
            video_path: Path to video file (MP4)
            caption: Video caption
            thumb_offset: Thumbnail offset in milliseconds

        Returns:
            Media creation result with ID
        """
        account_id = self._get_instagram_account_id()
        video_path = Path(video_path)

        if not video_path.exists():
            raise MediaUploadError(f"Video not found: {video_path}")

        # Validate video format
        if video_path.suffix.lower() != ".mp4":
            raise MediaUploadError("Video must be MP4 format")

        # Upload video to accessible URL
        video_url = self._upload_media_file(video_path)

        # Step 1: Create media container for reel
        container_data = {
            "video_url": video_url,
            "media_type": self.MEDIA_TYPE_VIDEO,
            "caption": caption,
            "thumb_offset": str(thumb_offset),
        }

        logger.debug("Creating reel container...")
        container_result = self.client.post(
            f"/{account_id}/media",
            data=container_data,
        )

        container_id = container_result.get("id")

        if not container_id:
            raise MediaUploadError("Failed to create reel container")

        # Step 2: Publish the reel
        return self._publish_media(container_id)

    def post_carousel(
        self,
        media_paths: List[str],
        caption: str = "",
    ) -> Dict[str, Any]:
        """
        Post carousel (multiple images/videos) to Instagram.

        Args:
            media_paths: List of paths to media files
            caption: Carousel caption

        Returns:
            Media creation result with ID
        """
        account_id = self._get_instagram_account_id()

        if len(media_paths) < 2:
            raise MediaUploadError("Carousel requires at least 2 media items")

        if len(media_paths) > 10:
            raise MediaUploadError("Carousel cannot exceed 10 media items")

        # Step 1: Create child containers for each media
        children_ids = []

        for media_path in media_paths:
            media_path = Path(media_path)

            if not media_path.exists():
                raise MediaUploadError(f"Media not found: {media_path}")

            # Determine media type
            is_video = media_path.suffix.lower() == ".mp4"
            media_url = self._upload_media_file(media_path)

            child_data = {
                "media_type": self.MEDIA_TYPE_VIDEO if is_video else self.MEDIA_TYPE_IMAGE,
                "is_carousel_item": "true",
            }

            if is_video:
                child_data["video_url"] = media_url
            else:
                child_data["image_url"] = media_url

            logger.debug(f"Creating carousel item: {media_path.name}")
            child_result = self.client.post(
                f"/{account_id}/media",
                data=child_data,
            )

            child_id = child_result.get("id")
            if child_id:
                children_ids.append(child_id)

        if len(children_ids) != len(media_paths):
            raise MediaUploadError("Failed to create all carousel items")

        # Step 2: Create parent carousel container
        carousel_data = {
            "media_type": self.MEDIA_TYPE_CAROUSEL,
            "caption": caption,
            "children": ",".join(children_ids),
        }

        logger.debug("Creating carousel container...")
        container_result = self.client.post(
            f"/{account_id}/media",
            data=carousel_data,
        )

        container_id = container_result.get("id")

        if not container_id:
            raise MediaUploadError("Failed to create carousel container")

        # Step 3: Publish the carousel
        return self._publish_media(container_id)

    def _upload_media_file(self, file_path: Path) -> str:
        """
        Upload media file and return accessible URL.

        For production, this should upload to a public CDN.
        For development, uses a placeholder service or local URL.

        Args:
            file_path: Path to media file

        Returns:
            Public URL for the media file
        """
        # For production: Upload to your CDN or cloud storage
        # For this implementation, we'll use a simple approach

        # Option 1: Use a public URL (user must host files)
        # Return the path as-is if it's already a URL
        if str(file_path).startswith("http"):
            return str(file_path)

        # Option 2: For local development, provide instructions
        logger.warning(
            f"Local file detected: {file_path}\n"
            "For Instagram posting, media must be accessible via public URL.\n"
            "Options:\n"
            "1. Upload to a public CDN/storage (S3, Cloudinary, etc.)\n"
            "2. Use a publicly accessible URL\n"
            "3. Set up a local tunnel (ngrok) for development"
        )

        # Return file:// URL (won't work in production, but shows the flow)
        return f"file://{file_path.absolute()}"

    def _publish_media(self, container_id: str) -> Dict[str, Any]:
        """
        Publish a media container.

        Args:
            container_id: Media container ID

        Returns:
            Publication result
        """
        account_id = self._get_instagram_account_id()

        logger.debug("Publishing media...")
        result = self.client.post(
            f"/{account_id}/media_publish",
            data={"creation_id": container_id},
        )

        media_id = result.get("id")
        logger.info(f"✓ Published to Instagram (ID: {media_id})")

        return result

    def get_insights(
        self,
        days: int = 7,
        metrics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Get Instagram Business Account insights.

        Args:
            days: Number of days to fetch
            metrics: List of metrics to fetch

        Returns:
            Insights data
        """
        account_id = self._get_instagram_account_id()

        if metrics is None:
            metrics = [
                "impressions",
                "reach",
                "profile_views",
                "follower_count",
                "email_contacts",
                "get_directions_clicks",
                "website_clicks",
            ]

        metrics_str = ",".join(metrics)

        data = self.client.get(
            f"/{account_id}/insights",
            params={
                "metric": metrics_str,
                "period": "day",
            },
        )

        formatted = {"account_id": account_id, "metrics": {}}

        for metric_data in data.get("data", []):
            metric_name = metric_data.get("name")
            values = metric_data.get("values", [])
            formatted["metrics"][metric_name] = values

        logger.info(f"✓ Retrieved {len(metrics)} Instagram metrics")

        return formatted

    def get_media(
        self,
        limit: int = 10,
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get recent media from Instagram account.

        Args:
            limit: Maximum number of media items
            fields: Fields to retrieve

        Returns:
            List of media items
        """
        account_id = self._get_instagram_account_id()

        if fields is None:
            fields = [
                "id",
                "caption",
                "media_type",
                "media_url",
                "permalink",
                "timestamp",
                "like_count",
                "comments_count",
            ]

        fields_str = ",".join(fields)

        data = self.client.get(
            f"/{account_id}/media",
            params={
                "fields": fields_str,
                "limit": limit,
            },
        )

        media = data.get("data", [])
        logger.info(f"✓ Retrieved {len(media)} media items")

        return media

    def get_media_insights(self, media_id: str) -> Dict[str, Any]:
        """
        Get insights for a specific media item.

        Args:
            media_id: Instagram media ID

        Returns:
            Media insights data
        """
        data = self.client.get(
            f"/{media_id}/insights",
            params={
                "metric": "impressions,reach,likes,saves,comments,shares",
            },
        )

        formatted = {"media_id": media_id, "metrics": {}}

        for metric_data in data.get("data", []):
            metric_name = metric_data.get("name")
            values = metric_data.get("values", [])
            if values:
                formatted["metrics"][metric_name] = values[0].get("value")

        return formatted

    def get_stories(self) -> List[Dict[str, Any]]:
        """
        Get active stories.

        Returns:
            List of story media items
        """
        account_id = self._get_instagram_account_id()

        data = self.client.get(
            f"/{account_id}/stories",
            params={
                "fields": "id,media_type,media_url,timestamp,expiring_at",
            },
        )

        stories = data.get("data", [])
        logger.info(f"✓ Found {len(stories)} active story/stories")

        return stories
