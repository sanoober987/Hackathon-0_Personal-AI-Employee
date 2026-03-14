"""Base API client with retry logic and error handling."""

import time
from typing import Optional, Dict, Any, List
from functools import wraps

import requests

from core.errors import (
    MetaAPIError,
    RateLimitError,
    TokenExpiredError,
    ErrorParser,
)
from utils.logger import get_logger

logger = get_logger("meta-automation")


def retry_on_rate_limit(max_retries: int = 3, base_delay: float = 1.0):
    """
    Decorator to retry requests on rate limit errors.

    Uses exponential backoff: delay = base_delay * (2 ** retry_number)
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except RateLimitError as e:
                    last_exception = e
                    if attempt == max_retries:
                        break

                    retry_after = e.retry_after or (base_delay * (2**attempt))
                    logger.warning(
                        f"Rate limit hit, retrying in {retry_after:.1f}s "
                        f"(attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(retry_after)

            raise last_exception

        return wrapper

    return decorator


class MetaAPIClient:
    """
    Base client for Meta Graph API requests.

    Features:
    - Automatic retry on rate limits
    - Token expiration detection
    - App secret proof generation
    - Request/response logging
    """

    GRAPH_API_BASE = "https://graph.facebook.com"
    GRAPH_API_VERSION = "v21.0"

    def __init__(self, access_token: str, app_secret: Optional[str] = None):
        """
        Initialize API client.

        Args:
            access_token: Meta access token
            app_secret: Meta app secret (for app secret proof)
        """
        self.access_token = access_token
        self.app_secret = app_secret
        self.session = requests.Session()
        self._use_app_secret_proof = app_secret is not None

    def _get_app_secret_proof(self) -> Optional[str]:
        """Generate app secret proof if app secret is available."""
        if not self.app_secret or not self._use_app_secret_proof:
            return None

        import hashlib
        import hmac

        return hmac.new(
            self.app_secret.encode("utf-8"),
            self.access_token.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _build_params(
        self, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Build request parameters with common defaults."""
        base_params = {
            "access_token": self.access_token,
        }

        if self._use_app_secret_proof:
            proof = self._get_app_secret_proof()
            if proof:
                base_params["appsecret_proof"] = proof

        if params:
            base_params.update(params)

        return base_params

    @retry_on_rate_limit(max_retries=3, base_delay=1.0)
    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        Make GET request to Graph API.

        Args:
            endpoint: API endpoint (e.g., "/me/accounts")
            params: Query parameters
            timeout: Request timeout in seconds

        Returns:
            Parsed JSON response

        Raises:
            MetaAPIError: On API error
            TokenExpiredError: On token expiration
            RateLimitError: On rate limit exceeded
        """
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}{endpoint}"
        request_params = self._build_params(params)

        logger.debug(f"GET {url} params={request_params}")

        try:
            response = self.session.get(url, params=request_params, timeout=timeout)
            response.raise_for_status()
            data = response.json()

            if "error" in data:
                raise ErrorParser.parse(data)

            return data

        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for {endpoint}")
            raise MetaAPIError(f"Request timeout: {endpoint}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise MetaAPIError(f"Request failed: {e}")

    @retry_on_rate_limit(max_retries=3, base_delay=1.0)
    def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        timeout: int = 60,
    ) -> Dict[str, Any]:
        """
        Make POST request to Graph API.

        Args:
            endpoint: API endpoint (e.g., "/{page-id}/feed")
            data: Form data
            files: Files to upload
            timeout: Request timeout in seconds

        Returns:
            Parsed JSON response

        Raises:
            MetaAPIError: On API error
            TokenExpiredError: On token expiration
            RateLimitError: On rate limit exceeded
        """
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}{endpoint}"
        request_data = self._build_params(data)

        logger.debug(f"POST {url}")

        try:
            if files:
                # Multipart form data for file uploads
                response = self.session.post(
                    url,
                    data=request_data,
                    files=files,
                    timeout=timeout,
                )
            else:
                response = self.session.post(
                    url,
                    data=request_data,
                    timeout=timeout,
                )

            response.raise_for_status()
            result = response.json()

            if "error" in result:
                raise ErrorParser.parse(result)

            return result

        except requests.exceptions.Timeout:
            logger.error(f"Request timeout for {endpoint}")
            raise MetaAPIError(f"Request timeout: {endpoint}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise MetaAPIError(f"Request failed: {e}")

    @retry_on_rate_limit(max_retries=3, base_delay=1.0)
    def delete(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        Make DELETE request to Graph API.

        Args:
            endpoint: API endpoint
            params: Query parameters
            timeout: Request timeout in seconds

        Returns:
            Parsed JSON response
        """
        url = f"{self.GRAPH_API_BASE}/{self.GRAPH_API_VERSION}{endpoint}"
        request_params = self._build_params(params)

        logger.debug(f"DELETE {url}")

        try:
            response = self.session.delete(
                url, params=request_params, timeout=timeout
            )
            response.raise_for_status()
            result = response.json()

            if "error" in result:
                raise ErrorParser.parse(result)

            return result

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise MetaAPIError(f"Request failed: {e}")

    def get_all_pages(
        self, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Get all pages of results (handle pagination).

        Args:
            endpoint: API endpoint
            params: Query parameters

        Returns:
            List of all results across pages
        """
        all_data = []
        next_url = None

        while True:
            if next_url:
                # Use next page URL
                response = requests.get(next_url, timeout=30)
                response.raise_for_status()
                data = response.json()
            else:
                # First request
                data = self.get(endpoint, params)

            all_data.extend(data.get("data", []))

            # Check for next page
            paging = data.get("paging", {})
            next_url = paging.get("next")

            if not next_url:
                break

        return all_data
