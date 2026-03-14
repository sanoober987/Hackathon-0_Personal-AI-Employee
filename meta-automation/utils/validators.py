"""Input validation utilities."""

import re
from pathlib import Path
from typing import Optional, Tuple

from core.errors import InvalidRequestError


def validate_iso_datetime(dt_string: str) -> bool:
    """
    Validate ISO 8601 datetime string.

    Args:
        dt_string: Datetime string to validate

    Returns:
        True if valid ISO 8601 format
    """
    from datetime import datetime

    formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]

    for fmt in formats:
        try:
            datetime.strptime(dt_string, fmt)
            return True
        except ValueError:
            continue

    return False


def validate_image_path(image_path: str) -> Tuple[bool, str]:
    """
    Validate image file for posting.

    Args:
        image_path: Path to image file

    Returns:
        Tuple of (is_valid, error_message)
    """
    path = Path(image_path)

    if not path.exists():
        return False, f"File not found: {image_path}"

    valid_extensions = {".jpg", ".jpeg", ".png"}
    if path.suffix.lower() not in valid_extensions:
        return False, f"Invalid format. Must be one of: {valid_extensions}"

    # Check file size (max 8MB for most platforms)
    max_size = 8 * 1024 * 1024  # 8MB
    file_size = path.stat().st_size

    if file_size > max_size:
        return False, f"File too large ({file_size / 1024 / 1024:.1f}MB). Max: 8MB"

    return True, ""


def validate_video_path(video_path: str) -> Tuple[bool, str]:
    """
    Validate video file for posting.

    Args:
        video_path: Path to video file

    Returns:
        Tuple of (is_valid, error_message)
    """
    path = Path(video_path)

    if not path.exists():
        return False, f"File not found: {video_path}"

    if path.suffix.lower() != ".mp4":
        return False, "Video must be MP4 format"

    # Check file size (max 4GB for Instagram)
    max_size = 4 * 1024 * 1024 * 1024  # 4GB
    file_size = path.stat().st_size

    if file_size > max_size:
        return False, f"File too large ({file_size / 1024 / 1024 / 1024:.1f}GB). Max: 4GB"

    return True, ""


def validate_caption(caption: str, platform: str = "facebook") -> Tuple[bool, str]:
    """
    Validate caption text.

    Args:
        caption: Caption text
        platform: "facebook" or "instagram"

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not caption:
        return True, ""  # Empty caption is allowed

    max_length = 2200 if platform == "facebook" else 2200

    if len(caption) > max_length:
        return False, f"Caption too long ({len(caption)} chars). Max: {max_length}"

    return True, ""


def validate_hashtags(caption: str) -> list:
    """
    Extract and validate hashtags from caption.

    Args:
        caption: Caption text

    Returns:
        List of valid hashtags
    """
    hashtag_pattern = re.compile(r"#(\w+)")
    hashtags = hashtag_pattern.findall(caption)

    valid_hashtags = []
    for tag in hashtags:
        # Instagram: max 30 hashtags, max 30 chars each
        if len(tag) <= 30 and len(valid_hashtags) < 30:
            valid_hashtags.append(f"#{tag}")

    return valid_hashtags


def validate_url(url: str) -> bool:
    """
    Validate URL format.

    Args:
        url: URL string to validate

    Returns:
        True if valid URL format
    """
    url_pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
        r"localhost|"
        r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )

    return bool(url_pattern.match(url))


def validate_post_content(
    platform: str,
    post_type: str,
    content: str,
    caption: str = "",
) -> Tuple[bool, str]:
    """
    Validate complete post content.

    Args:
        platform: "facebook" or "instagram"
        post_type: "text", "image", "video", "reel"
        content: Text content or file path
        caption: Post caption

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Validate caption
    caption_valid, caption_error = validate_caption(caption, platform)
    if not caption_valid:
        return False, caption_error

    # Validate based on type
    if post_type == "text":
        if not content or len(content) > 63206:
            return False, "Text content invalid or too long"

    elif post_type in ("image", "video"):
        if platform == "instagram":
            if post_type == "image":
                valid, error = validate_image_path(content)
            else:
                valid, error = validate_video_path(content)

            if not valid:
                return False, error

    return True, ""
