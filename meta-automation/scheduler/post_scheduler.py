"""Post scheduler for automated social media posting."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

import schedule
import threading
import time

from core.auth import MetaAuthManager
from services.facebook import FacebookService
from services.instagram import InstagramService
from utils.logger import get_logger

logger = get_logger("meta-automation")


class ScheduledPost:
    """Represents a scheduled post."""

    def __init__(
        self,
        post_id: str,
        platform: str,
        post_type: str,
        content: str,
        caption: str = "",
        scheduled_time: str = "",
        status: str = "pending",
        created_at: Optional[str] = None,
        result: Optional[Dict[str, Any]] = None,
    ):
        self.post_id = post_id
        self.platform = platform  # "facebook" or "instagram"
        self.post_type = post_type  # "text", "image", "video", "reel", "carousel"
        self.content = content  # Text or file path
        self.caption = caption
        self.scheduled_time = scheduled_time  # ISO 8601 format
        self.status = status  # "pending", "published", "failed", "cancelled"
        self.created_at = created_at or datetime.now().isoformat()
        self.result = result

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "post_id": self.post_id,
            "platform": self.platform,
            "post_type": self.post_type,
            "content": self.content,
            "caption": self.caption,
            "scheduled_time": self.scheduled_time,
            "status": self.status,
            "created_at": self.created_at,
            "result": self.result,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ScheduledPost":
        """Create from dictionary."""
        return cls(**data)

    def is_due(self) -> bool:
        """Check if post is due for publishing."""
        if not self.scheduled_time:
            return True

        try:
            scheduled_dt = datetime.fromisoformat(self.scheduled_time)
            return datetime.now() >= scheduled_dt
        except ValueError:
            return False


class PostScheduler:
    """
    Scheduler for automated social media posting.

    Features:
    - Schedule posts for future publishing
    - Persistent storage of scheduled posts
    - Background daemon for automatic publishing
    - Post queue management
    """

    def __init__(
        self,
        auth_manager: Optional[MetaAuthManager] = None,
        data_file: str = "./data/scheduled_posts.json",
    ):
        """
        Initialize scheduler.

        Args:
            auth_manager: Auth manager instance
            data_file: Path to store scheduled posts
        """
        self.auth = auth_manager or MetaAuthManager()
        self.facebook = FacebookService(self.auth)
        self.instagram = InstagramService(self.auth)
        self.data_file = Path(data_file)

        # Ensure data directory exists
        self.data_file.parent.mkdir(parents=True, exist_ok=True)

        # In-memory post queue
        self._posts: List[ScheduledPost] = []
        self._running = False
        self._thread: Optional[threading.Thread] = None

        # Load existing posts
        self._load_posts()

    def _load_posts(self) -> None:
        """Load scheduled posts from file."""
        if not self.data_file.exists():
            self._posts = []
            return

        with open(self.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._posts = [
            ScheduledPost.from_dict(p) for p in data.get("posts", [])
        ]

        logger.debug(f"Loaded {len(self._posts)} scheduled posts")

    def _save_posts(self) -> None:
        """Save scheduled posts to file."""
        data = {"posts": [p.to_dict() for p in self._posts]}

        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        logger.debug("Saved scheduled posts")

    def add_post(
        self,
        platform: str,
        post_type: str,
        content: str,
        caption: str = "",
        scheduled_time: Optional[str] = None,
    ) -> ScheduledPost:
        """
        Add a post to the schedule.

        Args:
            platform: "facebook" or "instagram"
            post_type: "text", "image", "video", "reel", "carousel"
            content: Text content or file path
            caption: Post caption
            scheduled_time: ISO 8601 datetime (publishes immediately if None)

        Returns:
            Created ScheduledPost object
        """
        post_id = f"post_{uuid.uuid4().hex[:8]}"

        post = ScheduledPost(
            post_id=post_id,
            platform=platform,
            post_type=post_type,
            content=content,
            caption=caption,
            scheduled_time=scheduled_time or datetime.now().isoformat(),
            status="pending",
        )

        self._posts.append(post)
        self._save_posts()

        logger.info(f"✓ Scheduled {platform} {post_type} post (ID: {post_id})")

        return post

    def add_facebook_text(
        self,
        message: str,
        scheduled_time: Optional[str] = None,
    ) -> ScheduledPost:
        """Schedule a Facebook text post."""
        return self.add_post(
            platform="facebook",
            post_type="text",
            content=message,
            caption="",
            scheduled_time=scheduled_time,
        )

    def add_facebook_image(
        self,
        image_path: str,
        caption: str = "",
        scheduled_time: Optional[str] = None,
    ) -> ScheduledPost:
        """Schedule a Facebook image post."""
        return self.add_post(
            platform="facebook",
            post_type="image",
            content=image_path,
            caption=caption,
            scheduled_time=scheduled_time,
        )

    def add_instagram_image(
        self,
        image_path: str,
        caption: str = "",
        scheduled_time: Optional[str] = None,
    ) -> ScheduledPost:
        """Schedule an Instagram image post."""
        return self.add_post(
            platform="instagram",
            post_type="image",
            content=image_path,
            caption=caption,
            scheduled_time=scheduled_time,
        )

    def add_instagram_reel(
        self,
        video_path: str,
        caption: str = "",
        scheduled_time: Optional[str] = None,
    ) -> ScheduledPost:
        """Schedule an Instagram reel."""
        return self.add_post(
            platform="instagram",
            post_type="reel",
            content=video_path,
            caption=caption,
            scheduled_time=scheduled_time,
        )

    def cancel_post(self, post_id: str) -> bool:
        """
        Cancel a scheduled post.

        Args:
            post_id: ID of the post to cancel

        Returns:
            True if cancelled successfully
        """
        for post in self._posts:
            if post.post_id == post_id and post.status == "pending":
                post.status = "cancelled"
                self._save_posts()
                logger.info(f"✓ Cancelled post {post_id}")
                return True

        logger.warning(f"Post {post_id} not found or already processed")
        return False

    def get_pending_posts(self) -> List[ScheduledPost]:
        """Get all pending posts."""
        return [p for p in self._posts if p.status == "pending"]

    def get_all_posts(self) -> List[ScheduledPost]:
        """Get all posts."""
        return self._posts

    def publish_post(self, post: ScheduledPost) -> bool:
        """
        Publish a scheduled post.

        Args:
            post: ScheduledPost to publish

        Returns:
            True if published successfully
        """
        try:
            if post.platform == "facebook":
                result = self._publish_facebook_post(post)
            elif post.platform == "instagram":
                result = self._publish_instagram_post(post)
            else:
                raise ValueError(f"Unknown platform: {post.platform}")

            post.status = "published"
            post.result = result
            self._save_posts()

            logger.info(f"✓ Published post {post.post_id} to {post.platform}")
            return True

        except Exception as e:
            post.status = "failed"
            post.result = {"error": str(e)}
            self._save_posts()

            logger.error(f"✗ Failed to publish post {post.post_id}: {e}")
            return False

    def _publish_facebook_post(self, post: ScheduledPost) -> Dict[str, Any]:
        """Publish a Facebook post."""
        if post.post_type == "text":
            return self.facebook.post_text(message=post.content)
        elif post.post_type == "image":
            return self.facebook.post_image(
                image_path=post.content,
                caption=post.caption,
            )
        elif post.post_type == "video":
            return self.facebook.post_video(
                video_path=post.content,
                title=post.caption[:50],
                description=post.caption,
            )
        else:
            raise ValueError(f"Unknown Facebook post type: {post.post_type}")

    def _publish_instagram_post(self, post: ScheduledPost) -> Dict[str, Any]:
        """Publish an Instagram post."""
        if post.post_type == "image":
            return self.instagram.post_image(
                image_path=post.content,
                caption=post.caption,
            )
        elif post.post_type == "reel":
            return self.instagram.post_reel(
                video_path=post.content,
                caption=post.caption,
            )
        elif post.post_type == "carousel":
            # Content should be comma-separated paths
            media_paths = post.content.split(",")
            return self.instagram.post_carousel(
                media_paths=media_paths,
                caption=post.caption,
            )
        else:
            raise ValueError(f"Unknown Instagram post type: {post.post_type}")

    def check_and_publish(self) -> int:
        """
        Check for due posts and publish them.

        Returns:
            Number of posts published
        """
        published_count = 0

        for post in self._posts:
            if post.status == "pending" and post.is_due():
                if self.publish_post(post):
                    published_count += 1

        return published_count

    def start_daemon(self, check_interval: int = 60) -> None:
        """
        Start background daemon for automatic publishing.

        Args:
            check_interval: Seconds between checks
        """
        if self._running:
            logger.warning("Daemon already running")
            return

        self._running = True

        def run_scheduler():
            logger.info("Scheduler daemon started")

            while self._running:
                try:
                    self.check_and_publish()
                except Exception as e:
                    logger.error(f"Scheduler error: {e}")

                time.sleep(check_interval)

        self._thread = threading.Thread(target=run_scheduler, daemon=True)
        self._thread.start()

        logger.info(f"✓ Scheduler running (checking every {check_interval}s)")

    def stop_daemon(self) -> None:
        """Stop the background daemon."""
        self._running = False

        if self._thread:
            self._thread.join(timeout=5)
            self._thread = None

        logger.info("✓ Scheduler daemon stopped")

    def is_running(self) -> bool:
        """Check if daemon is running."""
        return self._running

    def get_status(self) -> Dict[str, Any]:
        """Get scheduler status."""
        pending = self.get_pending_posts()
        next_post = None

        if pending:
            pending_sorted = sorted(pending, key=lambda p: p.scheduled_time)
            next_post = pending_sorted[0].to_dict()

        return {
            "running": self._running,
            "total_posts": len(self._posts),
            "pending_posts": len(pending),
            "published_posts": len([p for p in self._posts if p.status == "published"]),
            "failed_posts": len([p for p in self._posts if p.status == "failed"]),
            "next_post": next_post,
        }

    def clear_completed(self) -> int:
        """
        Remove completed (published/failed/cancelled) posts.

        Returns:
            Number of posts removed
        """
        initial_count = len(self._posts)
        self._posts = [p for p in self._posts if p.status == "pending"]
        removed_count = initial_count - len(self._posts)

        if removed_count > 0:
            self._save_posts()
            logger.info(f"Cleared {removed_count} completed posts")

        return removed_count
