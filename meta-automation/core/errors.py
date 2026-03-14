"""Custom exceptions for Meta Graph API."""

from typing import Optional, Dict, Any


class MetaAPIError(Exception):
    """Base exception for Meta API errors."""

    def __init__(
        self,
        message: str,
        error_code: Optional[int] = None,
        error_type: Optional[str] = None,
        raw_response: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.error_type = error_type
        self.raw_response = raw_response or {}
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class OAuthException(MetaAPIError):
    """OAuth authentication/authorization error."""

    pass


class TokenExpiredError(OAuthException):
    """Access token has expired."""

    pass


class PermissionDeniedError(OAuthException):
    """Required permission is missing."""

    pass


class RateLimitError(MetaAPIError):
    """API rate limit exceeded."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
        **kwargs,
    ):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class InvalidRequestError(MetaAPIError):
    """Invalid API request."""

    pass


class ResourceNotFoundError(MetaAPIError):
    """Requested resource not found."""

    pass


class InstagramNotConnectedError(MetaAPIError):
    """Instagram account not connected to Facebook Page."""

    pass


class MediaUploadError(MetaAPIError):
    """Failed to upload media."""

    pass


class ErrorParser:
    """Parse Meta API error responses."""

    # Error code mappings
    ERROR_CODE_MAP = {
        100: InvalidRequestError,
        190: TokenExpiredError,
        200: PermissionDeniedError,
        368: RateLimitError,
        613: RateLimitError,
        803: InstagramNotConnectedError,
    }

    @classmethod
    def parse(cls, response_data: Dict[str, Any]) -> MetaAPIError:
        """
        Parse error response and return appropriate exception.

        Args:
            response_data: Raw error response from API

        Returns:
            Appropriate MetaAPIError subclass
        """
        error = response_data.get("error", {})

        error_code = error.get("code")
        error_type = error.get("type", "")
        message = error.get("message", "Unknown error")
        error_subcode = error.get("error_subcode")

        # Check for OAuth exception
        if error_type == "OAuthException":
            exception_class = cls.ERROR_CODE_MAP.get(
                error_code, OAuthException
            )
        else:
            exception_class = cls.ERROR_CODE_MAP.get(error_code, MetaAPIError)

        # Add subcode info to message if present
        if error_subcode:
            message = f"{message} (subcode: {error_subcode})"

        return exception_class(
            message=message,
            error_code=error_code,
            error_type=error_type,
            raw_response=response_data,
        )

    @classmethod
    def is_oauth_error(cls, response_data: Dict[str, Any]) -> bool:
        """Check if response contains OAuth error."""
        error = response_data.get("error", {})
        return error.get("type") == "OAuthException"

    @classmethod
    def is_token_expired(cls, response_data: Dict[str, Any]) -> bool:
        """Check if token is expired."""
        error = response_data.get("error", {})
        return error.get("code") == 190

    @classmethod
    def is_rate_limit(cls, response_data: Dict[str, Any]) -> bool:
        """Check if rate limit exceeded."""
        error = response_data.get("error", {})
        return error.get("code") in (368, 613)
