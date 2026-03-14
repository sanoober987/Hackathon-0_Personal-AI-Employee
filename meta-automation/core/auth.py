"""Authentication and token management for Meta Graph API."""

import hashlib
import hmac
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from pathlib import Path
import json

import requests

from config.settings import get_settings, get_account_config
from core.errors import (
    MetaAPIError,
    OAuthException,
    TokenExpiredError,
    PermissionDeniedError,
    ErrorParser,
)
from utils.logger import get_logger

logger = get_logger("meta-automation")


class MetaAuthManager:
    """
    Manages Meta Graph API authentication and token lifecycle.

    Features:
    - Token validation
    - Token refresh
    - Permission verification
    - App secret proof generation
    """

    GRAPH_API_BASE = "https://graph.facebook.com"
    GRAPH_API_VERSION = "v21.0"

    REQUIRED_PERMISSIONS = [
        "pages_manage_posts",
        "pages_read_engagement",
        "pages_show_list",
        "instagram_basic",
        "instagram_content_publish",
        "instagram_manage_insights",
    ]

    def __init__(self):
        self.settings = get_settings()
        self.account_config = get_account_config()
        self._token_info: Optional[Dict[str, Any]] = None

    @property
    def access_token(self) -> str:
        """Get current access token."""
        return self.settings.access_token

    @property
    def app_id(self) -> str:
        """Get Meta App ID."""
        return self.settings.app_id

    @property
    def app_secret(self) -> str:
        """Get Meta App Secret."""
        return self.settings.app_secret

    def generate_app_secret_proof(self, access_token: Optional[str] = None) -> str:
        """
        Generate app secret proof for API requests.

        This adds an extra layer of security to API calls.

        Args:
            access_token: Access token to use (defaults to current token)

        Returns:
            HMAC-SHA256 hash of access token using app secret
        """
        token = access_token or self.access_token
        return hmac.new(
            self.app_secret.encode("utf-8"),
            token.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def validate_token(self) -> Dict[str, Any]:
        """
        Validate current access token.

        Returns:
            Token info including user ID, app ID, and expiration

        Raises:
            TokenExpiredError: If token is expired
            OAuthException: If token is invalid
        """
        logger.debug("Validating access token...")

        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}/me"
        params = {
            "fields": "id,name,email",
            "access_token": self.access_token,
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if "error" in data:
                raise ErrorParser.parse(data)

            # Get token debug info
            token_info = self._get_token_debug_info()
            self._token_info = token_info

            logger.info(f"✓ Token valid for user: {data.get('name', 'Unknown')}")
            return token_info

        except requests.exceptions.RequestException as e:
            logger.error(f"Token validation failed: {e}")
            raise MetaAPIError(f"Token validation failed: {e}")

    def _get_token_debug_info(self) -> Dict[str, Any]:
        """Get detailed token information."""
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}/debug_token"
        params = {
            "input_token": self.access_token,
            "access_token": f"{self.app_id}|{self.app_secret}",
        }

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise ErrorParser.parse(data)

        token_data = data.get("data", {})
        return {
            "is_valid": token_data.get("is_valid", False),
            "user_id": token_data.get("user_id"),
            "app_id": token_data.get("app_id"),
            "expires_at": token_data.get("expires_at"),
            "issued_at": token_data.get("issued_at"),
            "scopes": token_data.get("scopes", []),
            "type": token_data.get("type"),
        }

    def check_permissions(self) -> Dict[str, bool]:
        """
        Check if all required permissions are granted.

        Returns:
            Dictionary mapping permission names to granted status
        """
        if not self._token_info:
            self.validate_token()

        granted_scopes = set(self._token_info.get("scopes", []))
        permissions = {}

        for perm in self.REQUIRED_PERMISSIONS:
            permissions[perm] = perm in granted_scopes
            status = "✓" if permissions[perm] else "✗"
            logger.debug(f"  {status} {perm}")

        missing = [p for p, granted in permissions.items() if not granted]
        if missing:
            logger.warning(f"Missing permissions: {', '.join(missing)}")

        return permissions

    def refresh_token(self) -> str:
        """
        Exchange short-lived token for long-lived token.

        Note: Long-lived tokens last 60 days. Call this when token expires.

        Returns:
            New long-lived access token

        Raises:
            MetaAPIError: If token refresh fails
        """
        logger.info("Refreshing access token...")

        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}/oauth/access_token"
        params = {
            "grant_type": "fb_exchange_token",
            "client_id": self.app_id,
            "client_secret": self.app_secret,
            "fb_exchange_token": self.access_token,
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if "error" in data:
                raise ErrorParser.parse(data)

            new_token = data.get("access_token")
            expires_in = data.get("expires_in", 5184000)  # 60 days default

            logger.info(f"✓ Token refreshed, expires in {expires_in // 86400} days")

            # Save new token to .env (optional - user may want to do this manually)
            self._save_token_to_env(new_token)

            return new_token

        except requests.exceptions.RequestException as e:
            logger.error(f"Token refresh failed: {e}")
            raise MetaAPIError(f"Token refresh failed: {e}")

    def _save_token_to_env(self, new_token: str) -> None:
        """Save new token to .env file."""
        env_file = Path(".env")
        if not env_file.exists():
            logger.warning(".env file not found, skipping token save")
            return

        content = env_file.read_text(encoding="utf-8")
        new_lines = []

        for line in content.splitlines():
            if line.startswith("META_ACCESS_TOKEN="):
                new_lines.append(f"META_ACCESS_TOKEN={new_token}")
            else:
                new_lines.append(line)

        env_file.write_text("\n".join(new_lines), encoding="utf-8")
        logger.debug("Token saved to .env file")

    def get_expiration_info(self) -> Optional[Dict[str, Any]]:
        """
        Get token expiration information.

        Returns:
            Dictionary with expiration details or None if unavailable
        """
        if not self._token_info:
            try:
                self.validate_token()
            except MetaAPIError:
                return None

        expires_at = self._token_info.get("expires_at")
        if not expires_at:
            return None

        expires_dt = datetime.fromtimestamp(expires_at)
        now = datetime.now()
        time_remaining = expires_dt - now

        return {
            "expires_at": expires_dt.isoformat(),
            "expires_timestamp": expires_at,
            "days_remaining": time_remaining.days,
            "hours_remaining": time_remaining.seconds // 3600,
            "is_expiring_soon": time_remaining.days < 7,
            "is_expired": time_remaining.total_seconds() < 0,
        }

    def is_token_valid(self) -> bool:
        """Check if token is valid and not expiring soon."""
        try:
            exp_info = self.get_expiration_info()
            if not exp_info:
                return False
            return not exp_info["is_expired"] and not exp_info["is_expiring_soon"]
        except MetaAPIError:
            return False

    def get_page_access_token(
        self, page_id: str
    ) -> Dict[str, str]:
        """
        Get page-specific access token.

        Args:
            page_id: Facebook Page ID

        Returns:
            Dictionary with page access token
        """
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}/{page_id}"
        params = {
            "fields": "access_token,name",
            "access_token": self.access_token,
        }

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise ErrorParser.parse(data)

        return {
            "page_access_token": data.get("access_token"),
            "page_name": data.get("name"),
        }

    def get_user_pages(self) -> List[Dict[str, Any]]:
        """
        Get all pages the user manages.

        Returns:
            List of page information dictionaries
        """
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}/me/accounts"
        params = {
            "fields": "id,name,access_token,permissions",
            "access_token": self.access_token,
        }

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise ErrorParser.parse(data)

        pages = data.get("data", [])
        logger.info(f"Found {len(pages)} page(s)")

        return pages

    def setup_wizard(self) -> Dict[str, Any]:
        """
        Interactive setup wizard for authentication.

        Returns:
            Setup results including token status and permissions
        """
        logger.info("=" * 50)
        logger.info("Meta Graph API Setup Wizard")
        logger.info("=" * 50)

        results = {
            "token_valid": False,
            "permissions_ok": False,
            "pages": [],
            "missing_permissions": [],
        }

        # Step 1: Validate token
        logger.info("\n[Step 1/3] Validating access token...")
        try:
            token_info = self.validate_token()
            results["token_valid"] = True
            logger.info("✓ Token is valid")
        except MetaAPIError as e:
            logger.error(f"✗ Token validation failed: {e}")
            logger.info("\nTo get a token:")
            logger.info("1. Go to https://developers.facebook.com/tools/explorer/")
            logger.info("2. Select your app")
            logger.info("3. Click 'Get Token' > 'Get User Access Token'")
            logger.info("4. Select required permissions")
            logger.info("5. Copy the token to your .env file")
            return results

        # Step 2: Check permissions
        logger.info("\n[Step 2/3] Checking permissions...")
        permissions = self.check_permissions()
        missing = [p for p, granted in permissions.items() if not granted]

        if missing:
            results["missing_permissions"] = missing
            logger.warning(f"Missing {len(missing)} permission(s)")
            logger.info("\nTo add permissions:")
            logger.info("1. Go to Graph API Explorer")
            logger.info("2. Generate new token with missing permissions")
            logger.info("3. Submit app for review (if required)")
        else:
            results["permissions_ok"] = True
            logger.info("✓ All required permissions granted")

        # Step 3: Get pages
        logger.info("\n[Step 3/3] Fetching managed pages...")
        try:
            pages = self.get_user_pages()
            results["pages"] = pages

            for page in pages:
                logger.info(f"  • {page.get('name')} (ID: {page.get('id')})")

        except MetaAPIError as e:
            logger.error(f"Failed to fetch pages: {e}")

        logger.info("\n" + "=" * 50)
        if results["token_valid"] and results["permissions_ok"]:
            logger.info("✓ Setup complete! Ready to use.")
        else:
            logger.info("⚠ Setup incomplete. Please address the issues above.")
        logger.info("=" * 50)

        return results
