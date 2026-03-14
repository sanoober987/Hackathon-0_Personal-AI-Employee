"""Analytics and insights service for Facebook and Instagram."""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

from core.auth import MetaAuthManager
from services.facebook import FacebookService
from services.instagram import InstagramService
from utils.logger import get_logger

logger = get_logger("meta-automation")


class AnalyticsService:
    """
    Unified analytics service for Facebook and Instagram.

    Features:
    - Combined analytics dashboard
    - Cross-platform insights
    - Trend analysis
    - Report generation
    """

    def __init__(self, auth_manager: Optional[MetaAuthManager] = None):
        """
        Initialize analytics service.

        Args:
            auth_manager: Auth manager instance
        """
        self.auth = auth_manager or MetaAuthManager()
        self.facebook = FacebookService(self.auth)
        self.instagram = InstagramService(self.auth)

    def get_facebook_analytics(
        self,
        days: int = 7,
        include_posts: bool = True,
    ) -> Dict[str, Any]:
        """
        Get comprehensive Facebook analytics.

        Args:
            days: Number of days to analyze
            include_posts: Whether to include recent posts

        Returns:
            Facebook analytics report
        """
        logger.info(f"Fetching Facebook analytics for {days} days...")

        report = {
            "platform": "Facebook",
            "period": {"days": days},
            "generated_at": datetime.now().isoformat(),
        }

        # Get page info
        try:
            page_info = self.facebook.get_page_info()
            report["page"] = {
                "id": page_info.get("id"),
                "name": page_info.get("name"),
                "followers": page_info.get("followers_count"),
                "likes": page_info.get("likes"),
            }
        except Exception as e:
            logger.warning(f"Could not fetch page info: {e}")
            report["page"] = {"error": str(e)}

        # Get insights
        try:
            insights = self.facebook.get_insights(days=days)
            report["insights"] = self._format_insights(insights, days)
        except Exception as e:
            logger.warning(f"Could not fetch insights: {e}")
            report["insights"] = {"error": str(e)}

        # Get recent posts
        if include_posts:
            try:
                posts = self.facebook.get_posts(limit=10)
                report["recent_posts"] = [
                    {
                        "id": p.get("id"),
                        "message": p.get("message", "")[:100] if p.get("message") else None,
                        "created_time": p.get("created_time"),
                        "permalink": p.get("permalink_url"),
                    }
                    for p in posts
                ]
            except Exception as e:
                logger.warning(f"Could not fetch posts: {e}")

        return report

    def get_instagram_analytics(
        self,
        days: int = 7,
        include_media: bool = True,
    ) -> Dict[str, Any]:
        """
        Get comprehensive Instagram analytics.

        Args:
            days: Number of days to analyze
            include_media: Whether to include recent media

        Returns:
            Instagram analytics report
        """
        logger.info(f"Fetching Instagram analytics for {days} days...")

        report = {
            "platform": "Instagram",
            "period": {"days": days},
            "generated_at": datetime.now().isoformat(),
        }

        # Get account info
        try:
            account_info = self.instagram.get_account_info()
            report["account"] = {
                "id": account_info.get("id"),
                "username": account_info.get("username"),
                "name": account_info.get("name"),
                "followers": account_info.get("followers_count"),
                "following": account_info.get("follows_count"),
                "media_count": account_info.get("media_count"),
            }
        except Exception as e:
            logger.warning(f"Could not fetch account info: {e}")
            report["account"] = {"error": str(e)}

        # Get insights
        try:
            insights = self.instagram.get_insights(days=days)
            report["insights"] = self._format_insights(insights, days)
        except Exception as e:
            logger.warning(f"Could not fetch insights: {e}")
            report["insights"] = {"error": str(e)}

        # Get recent media
        if include_media:
            try:
                media = self.instagram.get_media(limit=10)
                report["recent_media"] = [
                    {
                        "id": m.get("id"),
                        "caption": m.get("caption", "")[:100] if m.get("caption") else None,
                        "media_type": m.get("media_type"),
                        "timestamp": m.get("timestamp"),
                        "permalink": m.get("permalink"),
                        "like_count": m.get("like_count"),
                        "comments_count": m.get("comments_count"),
                    }
                    for m in media
                ]
            except Exception as e:
                logger.warning(f"Could not fetch media: {e}")

        return report

    def get_combined_analytics(
        self,
        days: int = 7,
    ) -> Dict[str, Any]:
        """
        Get combined analytics for both platforms.

        Args:
            days: Number of days to analyze

        Returns:
            Combined analytics report
        """
        logger.info("Generating combined analytics report...")

        fb_report = self.get_facebook_analytics(days, include_posts=True)
        ig_report = self.get_instagram_analytics(days, include_media=True)

        combined = {
            "period": {"days": days},
            "generated_at": datetime.now().isoformat(),
            "facebook": fb_report,
            "instagram": ig_report,
            "summary": self._generate_summary(fb_report, ig_report),
        }

        return combined

    def _format_insights(
        self,
        insights: Dict[str, Any],
        days: int,
    ) -> Dict[str, Any]:
        """Format insights data for reporting."""
        metrics = insights.get("metrics", {})
        formatted = {}

        for metric_name, values in metrics.items():
            if values:
                # Calculate totals and averages
                numeric_values = [
                    v.get("value", 0) for v in values if v.get("value")
                ]

                if numeric_values:
                    formatted[metric_name] = {
                        "total": sum(numeric_values),
                        "average": sum(numeric_values) / len(numeric_values),
                        "daily": [
                            {"date": v.get("end_time", "")[:10], "value": v.get("value")}
                            for v in values
                        ],
                    }

        return formatted

    def _generate_summary(
        self,
        fb_report: Dict[str, Any],
        ig_report: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate executive summary from both reports."""
        summary = {
            "total_followers": 0,
            "total_reach": 0,
            "total_posts": 0,
            "top_platform": None,
        }

        # Calculate totals
        fb_followers = fb_report.get("page", {}).get("followers", 0) or 0
        ig_followers = ig_report.get("account", {}).get("followers", 0) or 0
        summary["total_followers"] = fb_followers + ig_followers

        # Determine top platform by followers
        if fb_followers > ig_followers:
            summary["top_platform"] = "Facebook"
        elif ig_followers > fb_followers:
            summary["top_platform"] = "Instagram"
        else:
            summary["top_platform"] = "Tied"

        # Count posts
        summary["total_posts"] = (
            len(fb_report.get("recent_posts", []))
            + len(ig_report.get("recent_media", []))
        )

        return summary

    def get_engagement_report(
        self,
        days: int = 7,
    ) -> Dict[str, Any]:
        """
        Get engagement-focused report.

        Args:
            days: Number of days

        Returns:
            Engagement report
        """
        report = {
            "period": {"days": days},
            "generated_at": datetime.now().isoformat(),
            "facebook": {},
            "instagram": {},
        }

        # Facebook engagement
        try:
            fb_insights = self.facebook.get_insights(
                days=days,
                metrics=[
                    "page_post_engagements",
                    "page_engaged_users",
                    "page_consumptions",
                ],
            )
            report["facebook"]["engagement"] = fb_insights.get("metrics", {})
        except Exception as e:
            report["facebook"]["error"] = str(e)

        # Instagram engagement
        try:
            ig_insights = self.instagram.get_insights(
                days=days,
                metrics=[
                    "likes",
                    "comments",
                    "saves",
                    "shares",
                ],
            )
            report["instagram"]["engagement"] = ig_insights.get("metrics", {})
        except Exception as e:
            report["instagram"]["error"] = str(e)

        return report

    def get_audience_report(self) -> Dict[str, Any]:
        """
        Get audience demographics report.

        Returns:
            Audience demographics (if available)
        """
        report = {
            "generated_at": datetime.now().isoformat(),
            "facebook": {},
            "instagram": {},
        }

        # Note: Demographics require additional permissions and may not be
        # available for all accounts. This is a placeholder for the structure.

        try:
            # Facebook demographics (requires pages_read_engagement)
            page_id = self.facebook._get_page_id()
            fb_data = self.facebook.client.get(
                f"/{page_id}/insights",
                params={
                    "metric": "page_fans_city,page_fans_country,page_fans_age_gender",
                },
            )
            report["facebook"]["demographics"] = fb_data.get("data", [])
        except Exception as e:
            report["facebook"]["demographics_error"] = str(e)

        try:
            # Instagram demographics
            account_id = self.instagram._get_instagram_account_id()
            ig_data = self.instagram.client.get(
                f"/{account_id}/insights",
                params={
                    "metric": "online_followers",
                },
            )
            report["instagram"]["online_followers"] = ig_data.get("data", [])
        except Exception as e:
            report["instagram"]["demographics_error"] = str(e)

        return report

    def export_report(
        self,
        days: int = 7,
        format: str = "json",
        output_path: Optional[str] = None,
    ) -> str:
        """
        Export analytics report to file.

        Args:
            days: Number of days
            format: Output format (json, md)
            output_path: Output file path

        Returns:
            Path to exported file
        """
        import json

        report = self.get_combined_analytics(days)

        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"analytics_report_{timestamp}.{format}"

        if format == "json":
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, default=str)
        elif format == "md":
            content = self._report_to_markdown(report)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
        else:
            raise ValueError(f"Unsupported format: {format}")

        logger.info(f"✓ Report exported to {output_path}")

        return output_path

    def _report_to_markdown(self, report: Dict[str, Any]) -> str:
        """Convert report to Markdown format."""
        md = ["# Social Media Analytics Report\n"]
        md.append(f"**Generated:** {report['generated_at']}\n")
        md.append(f"**Period:** {report['period']['days']} days\n")

        # Summary
        summary = report.get("summary", {})
        md.append("\n## Summary\n")
        md.append(f"- **Total Followers:** {summary.get('total_followers', 'N/A'):,}")
        md.append(f"- **Top Platform:** {summary.get('top_platform', 'N/A')}")
        md.append(f"- **Total Posts:** {summary.get('total_posts', 0)}")

        # Facebook section
        fb = report.get("facebook", {})
        md.append("\n---\n## Facebook\n")

        page = fb.get("page", {})
        if "name" in page:
            md.append(f"**Page:** {page.get('name')}\n")
            md.append(f"- Followers: {page.get('followers', 'N/A'):,}")
            md.append(f"- Likes: {page.get('likes', 'N/A'):,}")

        # Instagram section
        ig = report.get("instagram", {})
        md.append("\n---\n## Instagram\n")

        account = ig.get("account", {})
        if "username" in account:
            md.append(f"**Account:** @{account.get('username')}\n")
            md.append(f"- Followers: {account.get('followers', 'N/A'):,}")
            md.append(f"- Following: {account.get('following', 'N/A'):,}")
            md.append(f"- Posts: {account.get('media_count', 'N/A')}")

        return "\n".join(md)
