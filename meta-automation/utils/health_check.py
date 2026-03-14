"""Health check system for Meta Graph API automation."""

import time
from datetime import datetime
from typing import Dict, Any, List, Optional

from core.auth import MetaAuthManager
from core.errors import MetaAPIError
from services.facebook import FacebookService
from services.instagram import InstagramService
from utils.logger import get_logger

logger = get_logger("meta-automation")


class HealthStatus:
    """Health check status."""

    HEALTHY = "healthy"
    WARNING = "warning"
    UNHEALTHY = "unhealthy"


class HealthCheckResult:
    """Result of a single health check."""

    def __init__(
        self,
        name: str,
        status: str,
        message: str = "",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.status = status
        self.message = message
        self.details = details or {}
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp,
        }


class HealthChecker:
    """
    Comprehensive health check system.

    Checks:
    - Token validity and expiration
    - Facebook Page connection
    - Instagram account connection
    - API rate limits
    - Storage availability
    """

    def __init__(self, auth_manager: Optional[MetaAuthManager] = None):
        """
        Initialize health checker.

        Args:
            auth_manager: Auth manager instance
        """
        self.auth = auth_manager or MetaAuthManager()
        self.facebook = FacebookService(self.auth)
        self.instagram = InstagramService(self.auth)

    def run_all_checks(self) -> Dict[str, Any]:
        """
        Run all health checks.

        Returns:
            Comprehensive health report
        """
        logger.info("Running health checks...")

        results = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": HealthStatus.HEALTHY,
            "checks": [],
            "summary": {},
        }

        # Run individual checks
        checks = [
            self.check_token,
            self.check_facebook,
            self.check_instagram,
            self.check_permissions,
            self.check_storage,
        ]

        for check in checks:
            try:
                result = check()
                results["checks"].append(result.to_dict())

                if result.status == HealthStatus.UNHEALTHY:
                    results["overall_status"] = HealthStatus.UNHEALTHY
                elif (
                    result.status == HealthStatus.WARNING
                    and results["overall_status"] != HealthStatus.UNHEALTHY
                ):
                    results["overall_status"] = HealthStatus.WARNING

            except Exception as e:
                results["checks"].append(
                    HealthCheckResult(
                        name=check.__name__,
                        status=HealthStatus.UNHEALTHY,
                        message=str(e),
                    ).to_dict()
                )

        # Generate summary
        results["summary"] = self._generate_summary(results["checks"])

        return results

    def check_token(self) -> HealthCheckResult:
        """Check token validity and expiration."""
        try:
            token_info = self.auth.validate_token()
            exp_info = self.auth.get_expiration_info()

            if not exp_info:
                return HealthCheckResult(
                    name="Token Validity",
                    status=HealthStatus.WARNING,
                    message="Could not determine token expiration",
                )

            if exp_info["is_expired"]:
                return HealthCheckResult(
                    name="Token Validity",
                    status=HealthStatus.UNHEALTHY,
                    message="Token has expired",
                    details={"expired_at": exp_info["expires_at"]},
                )

            if exp_info["is_expiring_soon"]:
                days = exp_info["days_remaining"]
                return HealthCheckResult(
                    name="Token Validity",
                    status=HealthStatus.WARNING,
                    message=f"Token expires in {days} days",
                    details=exp_info,
                )

            return HealthCheckResult(
                name="Token Validity",
                status=HealthStatus.HEALTHY,
                message=f"Token valid (expires in {exp_info['days_remaining']} days)",
                details=exp_info,
            )

        except MetaAPIError as e:
            return HealthCheckResult(
                name="Token Validity",
                status=HealthStatus.UNHEALTHY,
                message=f"Token validation failed: {e}",
                details={"error_code": e.error_code},
            )

    def check_facebook(self) -> HealthCheckResult:
        """Check Facebook Page connection."""
        try:
            page_info = self.facebook.get_page_info()

            return HealthCheckResult(
                name="Facebook Connection",
                status=HealthStatus.HEALTHY,
                message=f"Connected to: {page_info.get('name')}",
                details={
                    "page_id": page_info.get("id"),
                    "page_name": page_info.get("name"),
                    "followers": page_info.get("followers_count"),
                },
            )

        except MetaAPIError as e:
            return HealthCheckResult(
                name="Facebook Connection",
                status=HealthStatus.UNHEALTHY,
                message=f"Facebook connection failed: {e}",
            )
        except Exception as e:
            return HealthCheckResult(
                name="Facebook Connection",
                status=HealthStatus.WARNING,
                message=f"No Facebook Page configured: {e}",
            )

    def check_instagram(self) -> HealthCheckResult:
        """Check Instagram account connection."""
        try:
            account_info = self.instagram.get_account_info()

            return HealthCheckResult(
                name="Instagram Connection",
                status=HealthStatus.HEALTHY,
                message=f"Connected to: @{account_info.get('username')}",
                details={
                    "account_id": account_info.get("id"),
                    "username": account_info.get("username"),
                    "followers": account_info.get("followers_count"),
                },
            )

        except MetaAPIError as e:
            if "instagram_business_account" in str(e).lower():
                return HealthCheckResult(
                    name="Instagram Connection",
                    status=HealthStatus.WARNING,
                    message="Instagram Business account not connected to Facebook Page",
                )
            return HealthCheckResult(
                name="Instagram Connection",
                status=HealthStatus.UNHEALTHY,
                message=f"Instagram connection failed: {e}",
            )
        except Exception as e:
            return HealthCheckResult(
                name="Instagram Connection",
                status=HealthStatus.WARNING,
                message=f"Instagram not configured: {e}",
            )

    def check_permissions(self) -> HealthCheckResult:
        """Check required API permissions."""
        try:
            permissions = self.auth.check_permissions()

            granted = sum(1 for v in permissions.values() if v)
            total = len(permissions)
            missing = [k for k, v in permissions.items() if not v]

            if missing:
                return HealthCheckResult(
                    name="Permissions",
                    status=HealthStatus.WARNING,
                    message=f"Missing {len(missing)} permission(s)",
                    details={
                        "granted": granted,
                        "total": total,
                        "missing": missing,
                    },
                )

            return HealthCheckResult(
                name="Permissions",
                status=HealthStatus.HEALTHY,
                message=f"All {total} permissions granted",
                details={"granted": granted, "total": total},
            )

        except MetaAPIError as e:
            return HealthCheckResult(
                name="Permissions",
                status=HealthStatus.UNHEALTHY,
                message=f"Permission check failed: {e}",
            )

    def check_storage(self) -> HealthCheckResult:
        """Check storage availability."""
        import os
        import shutil

        try:
            # Check if data directory is writable
            data_dir = self.auth.account_config.data_dir
            data_dir.mkdir(parents=True, exist_ok=True)

            # Check disk space
            stat = shutil.disk_usage(data_dir)
            free_gb = stat.free / (1024**3)

            if free_gb < 1:
                return HealthCheckResult(
                    name="Storage",
                    status=HealthStatus.WARNING,
                    message=f"Low disk space: {free_gb:.2f} GB free",
                    details={"free_gb": free_gb},
                )

            return HealthCheckResult(
                name="Storage",
                status=HealthStatus.HEALTHY,
                message=f"Storage OK ({free_gb:.2f} GB free)",
                details={"free_gb": free_gb},
            )

        except Exception as e:
            return HealthCheckResult(
                name="Storage",
                status=HealthStatus.UNHEALTHY,
                message=f"Storage check failed: {e}",
            )

    def _generate_summary(self, checks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary from check results."""
        healthy = sum(1 for c in checks if c["status"] == HealthStatus.HEALTHY)
        warning = sum(1 for c in checks if c["status"] == HealthStatus.WARNING)
        unhealthy = sum(1 for c in checks if c["status"] == HealthStatus.UNHEALTHY)

        return {
            "total_checks": len(checks),
            "healthy": healthy,
            "warning": warning,
            "unhealthy": unhealthy,
            "health_score": f"{healthy}/{len(checks)}",
        }

    def print_status(self, results: Optional[Dict[str, Any]] = None) -> None:
        """
        Print health check results in a readable format.

        Args:
            results: Health check results (runs new check if None)
        """
        if results is None:
            results = self.run_all_checks()

        status_icons = {
            HealthStatus.HEALTHY: "[OK]",
            HealthStatus.WARNING: "[WARN]",
            HealthStatus.UNHEALTHY: "[FAIL]",
        }

        print("\n" + "=" * 50)
        print(" META AUTOMATION HEALTH CHECK")
        print("=" * 50)

        for check in results["checks"]:
            icon = status_icons.get(check["status"], "?")
            print(f"\n{icon} {check['name']}")
            print(f"  Status: {check['status']}")
            print(f"  Message: {check['message']}")

            if check.get("details"):
                for key, value in check["details"].items():
                    if key not in ("missing",):  # Skip verbose details
                        print(f"  {key}: {value}")

        print("\n" + "-" * 50)
        summary = results["summary"]
        print(
            f"Overall: {results['overall_status']} "
            f"({summary['health_score']} checks passed)"
        )
        print("=" * 50 + "\n")

    def watch(self, interval: int = 300) -> None:
        """
        Continuously monitor health status.

        Args:
            interval: Seconds between checks
        """
        logger.info(f"Starting health watch (interval: {interval}s)")

        try:
            while True:
                results = self.run_all_checks()
                self.print_status(results)

                if results["overall_status"] == HealthStatus.UNHEALTHY:
                    logger.error("System unhealthy! Check the issues above.")

                time.sleep(interval)

        except KeyboardInterrupt:
            logger.info("Health watch stopped")
