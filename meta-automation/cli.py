#!/usr/bin/env python3
"""
Meta Graph API Automation CLI

Command-line interface for Facebook and Instagram automation.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import click
from datetime import datetime
from colorama import init, Fore, Style

# Initialize colorama
init()

from core.auth import MetaAuthManager
from core.errors import MetaAPIError
from services.facebook import FacebookService
from services.instagram import InstagramService
from services.analytics import AnalyticsService
from scheduler.post_scheduler import PostScheduler
from utils.health_check import HealthChecker
from utils.logger import setup_logger


@click.group()
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Enable verbose output",
)
@click.pass_context
def cli(ctx, verbose):
    """Meta Graph API Automation System

    Automate Facebook and Instagram posting, analytics, and management.
    """
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose

    # Setup logger
    log_level = "DEBUG" if verbose else "INFO"
    setup_logger("meta-automation", level=log_level)


# ============== AUTH COMMANDS ==============

@cli.group()
def auth():
    """Authentication and token management."""
    pass


@auth.command("validate")
@click.pass_context
def auth_validate(ctx):
    """Validate current access token."""
    click.echo("Validating access token...\n")

    try:
        manager = MetaAuthManager()
        token_info = manager.validate_token()

        click.echo(f"[OK] Token is valid")
        click.echo(f"  User ID: {token_info.get('user_id')}")
        click.echo(f"  App ID: {token_info.get('app_id')}")

        exp_info = manager.get_expiration_info()
        if exp_info:
            expires = exp_info.get("expires_at", "Unknown")
            days = exp_info.get("days_remaining", 0)
            click.echo(f"  Expires: {expires} ({days} days remaining)")

    except MetaAPIError as e:
        click.echo(f"[FAIL] Token validation failed: {e}")
        sys.exit(1)


@auth.command("refresh")
@click.pass_context
def auth_refresh(ctx):
    """Refresh expired access token."""
    click.echo("Refreshing access token...\n")

    try:
        manager = MetaAuthManager()
        new_token = manager.refresh_token()

        click.echo(f"[OK] Token refreshed successfully")
        click.echo(f"  New token: {new_token[:20]}...")

    except MetaAPIError as e:
        click.echo(f"[FAIL] Token refresh failed: {e}")
        sys.exit(1)


@auth.command("setup")
@click.pass_context
def auth_setup(ctx):
    """Interactive setup wizard for authentication."""
    manager = MetaAuthManager()
    results = manager.setup_wizard()

    if not results["token_valid"]:
        sys.exit(1)


@auth.command("permissions")
@click.pass_context
def auth_permissions(ctx):
    """Check granted permissions."""
    click.echo("Checking permissions...\n")

    try:
        manager = MetaAuthManager()
        permissions = manager.check_permissions()

        for perm, granted in permissions.items():
            icon = "[OK]" if granted else "[FAIL]"
            click.echo(f"  {icon} {perm}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Permission check failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== CONFIG COMMANDS ==============

@cli.group()
def config():
    """Configuration management."""
    pass


@config.command("show")
@click.pass_context
def config_show(ctx):
    """Show current configuration."""
    click.echo("Current Configuration:\n")

    try:
        manager = MetaAuthManager()
        account_config = manager.account_config.load()

        click.echo(f"Facebook Page ID: {account_config.get('facebook_page_id', 'Not configured')}")
        click.echo(f"Facebook Page Name: {account_config.get('facebook_page_name', 'Not configured')}")
        click.echo(f"Instagram Account ID: {account_config.get('instagram_account_id', 'Not configured')}")
        click.echo(f"Instagram Username: {account_config.get('instagram_username', 'Not configured')}")

    except Exception as e:
        click.echo(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")


@config.command("auto-discover")
@click.pass_context
def config_auto_discover(ctx):
    """Auto-discover and configure connected accounts."""
    click.echo("Auto-discovering accounts...\n")

    try:
        manager = MetaAuthManager()

        # Get pages
        click.echo("Fetching Facebook Pages...")
        pages = manager.get_user_pages()

        if not pages:
            click.echo(f"{Fore.RED}✗ No Facebook Pages found{Style.RESET_ALL}")
            sys.exit(1)

        # Use first page (or let user choose)
        page = pages[0]
        page_id = page["id"]
        page_name = page["name"]

        click.echo(f"[OK] Selected: {page_name} (ID: {page_id})")

        # Save page config
        manager.account_config.update(
            facebook_page_id=page_id,
            facebook_page_name=page_name,
        )

        # Try to get Instagram account
        click.echo("\nChecking for Instagram Business Account...")
        try:
            ig_service = InstagramService(manager)
            account_info = ig_service.get_account_info()

            ig_id = account_info.get("id")
            ig_username = account_info.get("username")

            click.echo(f"[OK] Connected: @{ig_username} (ID: {ig_id})")

            manager.account_config.update(
                instagram_account_id=ig_id,
                instagram_username=ig_username,
            )

        except MetaAPIError as e:
            if "instagram_business_account" in str(e).lower():
                click.echo("[WARN] No Instagram Business Account connected")
                click.echo("  Connect Instagram in Facebook Page Settings > Instagram")
            else:
                raise

        click.echo(f"\n[OK] Configuration saved!")

    except MetaAPIError as e:
        click.echo(f"[FAIL] Configuration failed: {e}")
        sys.exit(1)


# ============== FACEBOOK COMMANDS ==============

@cli.group()
def facebook():
    """Facebook Page operations."""
    pass


@facebook.command("post")
@click.argument("message")
@click.option("--schedule", help="Schedule post (ISO 8601 format)")
@click.pass_context
def facebook_post(ctx, message, schedule):
    """Post text to Facebook Page."""
    try:
        fb = FacebookService()
        result = fb.post_text(message, scheduled_time=schedule)

        if schedule:
            click.echo(f"[OK] Post scheduled")
        else:
            click.echo(f"[OK] Posted to Facebook")
        click.echo(f"  Post ID: {result.get('id')}")

    except MetaAPIError as e:
        click.echo(f"[FAIL] Failed: {e}")
        sys.exit(1)


@facebook.command("post-image")
@click.argument("image_path")
@click.option("--caption", "-c", default="", help="Image caption")
@click.option("--schedule", help="Schedule post (ISO 8601 format)")
@click.pass_context
def facebook_post_image(ctx, image_path, caption, schedule):
    """Post image to Facebook Page."""
    try:
        fb = FacebookService()
        result = fb.post_image(image_path, caption, scheduled_time=schedule)

        if schedule:
            click.echo(f"[OK] Image post scheduled")
        else:
            click.echo(f"[OK] Image posted to Facebook")
        click.echo(f"  Post ID: {result.get('id')}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@facebook.command("page-info")
@click.pass_context
def facebook_page_info(ctx):
    """Get Facebook Page information."""
    try:
        fb = FacebookService()
        info = fb.get_page_info()

        click.echo("\nPage Information")
        click.echo(f"  Name: {info.get('name')}")
        click.echo(f"  ID: {info.get('id')}")
        click.echo(f"  Username: @{info.get('username', 'N/A')}")
        click.echo(f"  Followers: {info.get('followers_count', 'N/A'):,}")
        click.echo(f"  Likes: {info.get('likes', 'N/A'):,}")
        click.echo(f"  Category: {info.get('category', 'N/A')}")
        click.echo(f"  About: {info.get('about', 'N/A')}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@facebook.command("posts")
@click.option("--limit", "-l", default=5, help="Number of posts to fetch")
@click.pass_context
def facebook_posts(ctx, limit):
    """Get recent Facebook posts."""
    try:
        fb = FacebookService()
        posts = fb.get_posts(limit=limit)

        click.echo("\nRecent Posts\n")

        for post in posts:
            click.echo(f"ID: {post.get('id')}")
            click.echo(f"  Created: {post.get('created_time')}")
            message = post.get('message', '')
            if message:
                preview = message[:100] + "..." if len(message) > 100 else message
                click.echo(f"  Message: {preview}")
            click.echo(f"  URL: {post.get('permalink_url')}")
            click.echo()

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== INSTAGRAM COMMANDS ==============

@cli.group()
def instagram():
    """Instagram Business operations."""
    pass


@instagram.command("post-image")
@click.argument("image_path")
@click.option("--caption", "-c", default="", help="Image caption")
@click.pass_context
def instagram_post_image(ctx, image_path, caption):
    """Post image to Instagram."""
    try:
        ig = InstagramService()
        result = ig.post_image(image_path, caption)

        click.echo(f"[OK] Posted to Instagram")
        click.echo(f"  Media ID: {result.get('id')}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@instagram.command("post-reel")
@click.argument("video_path")
@click.option("--caption", "-c", default="", help="Reel caption")
@click.pass_context
def instagram_post_reel(ctx, video_path, caption):
    """Post reel to Instagram."""
    try:
        ig = InstagramService()
        result = ig.post_reel(video_path, caption)

        click.echo(f"[OK] Reel posted to Instagram")
        click.echo(f"  Media ID: {result.get('id')}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@instagram.command("info")
@click.pass_context
def instagram_info(ctx):
    """Get Instagram account information."""
    try:
        ig = InstagramService()
        info = ig.get_account_info()

        click.echo("\nInstagram Account")
        click.echo(f"  Username: @{info.get('username')}")
        click.echo(f"  Name: {info.get('name')}")
        click.echo(f"  ID: {info.get('id')}")
        click.echo(f"  Followers: {info.get('followers_count', 'N/A'):,}")
        click.echo(f"  Following: {info.get('follows_count', 'N/A'):,}")
        click.echo(f"  Posts: {info.get('media_count', 'N/A')}")
        click.echo(f"  Bio: {info.get('biography', 'N/A')}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@instagram.command("media")
@click.option("--limit", "-l", default=5, help="Number of media to fetch")
@click.pass_context
def instagram_media(ctx, limit):
    """Get recent Instagram media."""
    try:
        ig = InstagramService()
        media = ig.get_media(limit=limit)

        click.echo("\nRecent Media\n")

        for item in media:
            click.echo(f"ID: {item.get('id')}")
            click.echo(f"  Type: {item.get('media_type')}")
            click.echo(f"  Posted: {item.get('timestamp')}")
            caption = item.get('caption', '')
            if caption:
                preview = caption[:50] + "..." if len(caption) > 50 else caption
                click.echo(f"  Caption: {preview}")
            click.echo(f"  Likes: {item.get('like_count', 'N/A')}")
            click.echo(f"  Comments: {item.get('comments_count', 'N/A')}")
            click.echo()

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== ANALYTICS COMMANDS ==============

@cli.group()
def analytics():
    """Analytics and insights."""
    pass


@analytics.command("facebook")
@click.option("--days", "-d", default=7, help="Number of days")
@click.pass_context
def analytics_facebook(ctx, days):
    """Get Facebook analytics."""
    try:
        from services.analytics import AnalyticsService
        analytics_svc = AnalyticsService()
        report = analytics_svc.get_facebook_analytics(days=days)

        click.echo("\nFacebook Analytics\n")

        page = report.get("page", {})
        if "name" in page:
            click.echo(f"Page: {page.get('name')}")
            click.echo(f"  Followers: {page.get('followers', 'N/A'):,}")

        insights = report.get("insights", {})
        if "metrics" in insights:
            click.echo("\nMetrics:")
            for metric, data in insights["metrics"].items():
                if isinstance(data, dict) and "total" in data:
                    click.echo(f"  {metric}: {data['total']:,.0f} (avg: {data['average']:.0f}/day)")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@analytics.command("instagram")
@click.option("--days", "-d", default=7, help="Number of days")
@click.pass_context
def analytics_instagram(ctx, days):
    """Get Instagram analytics."""
    try:
        from services.analytics import AnalyticsService
        analytics_svc = AnalyticsService()
        report = analytics_svc.get_instagram_analytics(days=days)

        click.echo("\nInstagram Analytics\n")

        account = report.get("account", {})
        if "username" in account:
            click.echo(f"Account: @{account.get('username')}")
            click.echo(f"  Followers: {account.get('followers', 'N/A'):,}")

        insights = report.get("insights", {})
        if "metrics" in insights:
            click.echo("\nMetrics:")
            for metric, data in insights["metrics"].items():
                if isinstance(data, dict) and "total" in data:
                    click.echo(f"  {metric}: {data['total']:,.0f} (avg: {data['average']:.0f}/day)")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@analytics.command("all")
@click.option("--days", "-d", default=7, help="Number of days")
@click.option("--export", "-e", is_flag=True, help="Export report to file")
@click.pass_context
def analytics_all(ctx, days, export):
    """Get combined analytics for all platforms."""
    try:
        from services.analytics import AnalyticsService
        analytics_svc = AnalyticsService()

        if export:
            output_path = analytics_svc.export_report(days=days, format="md")
            click.echo(f"[OK] Report exported to {output_path}")
        else:
            report = analytics_svc.get_combined_analytics(days=days)

            click.echo("\nCombined Analytics Report\n")

            summary = report.get("summary", {})
            click.echo(f"Total Followers: {summary.get('total_followers', 'N/A'):,}")
            click.echo(f"Top Platform: {summary.get('top_platform', 'N/A')}")
            click.echo(f"Total Posts: {summary.get('total_posts', 0)}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== SCHEDULE COMMANDS ==============

@cli.group()
def schedule():
    """Scheduled posts management."""
    pass


@schedule.command("list")
@click.option("--all", "-a", "show_all", is_flag=True, help="Show all posts (including completed)")
@click.pass_context
def schedule_list(ctx, show_all):
    """List scheduled posts."""
    try:
        scheduler = PostScheduler()
        posts = scheduler.get_all_posts() if show_all else scheduler.get_pending_posts()

        if not posts:
            click.echo("No scheduled posts.")
            return

        click.echo("\nScheduled Posts\n")

        for post in posts:
            status_icon = {
                "pending": "[PENDING]",
                "published": "[OK]",
                "failed": "[FAIL]",
                "cancelled": "[CANCELLED]",
            }.get(post.status, "?")

            click.echo(f"{status_icon} {post.post_id}")
            click.echo(f"  Platform: {post.platform}")
            click.echo(f"  Type: {post.post_type}")
            click.echo(f"  Scheduled: {post.scheduled_time}")
            click.echo(f"  Status: {post.status}")
            click.echo()

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@schedule.command("add-facebook")
@click.argument("message")
@click.option("--time", "-t", required=True, help="Schedule time (ISO 8601 format)")
@click.pass_context
def schedule_add_facebook(ctx, message, time):
    """Schedule a Facebook text post."""
    try:
        scheduler = PostScheduler()
        post = scheduler.add_facebook_text(message, scheduled_time=time)

        click.echo(f"[OK] Facebook post scheduled")
        click.echo(f"  Post ID: {post.post_id}")
        click.echo(f"  Time: {time}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@schedule.command("add-instagram")
@click.argument("image_path")
@click.option("--caption", "-c", default="", help="Image caption")
@click.option("--time", "-t", required=True, help="Schedule time (ISO 8601 format)")
@click.pass_context
def schedule_add_instagram(ctx, image_path, caption, time):
    """Schedule an Instagram image post."""
    try:
        scheduler = PostScheduler()
        post = scheduler.add_instagram_image(image_path, caption, scheduled_time=time)

        click.echo(f"[OK] Instagram post scheduled")
        click.echo(f"  Post ID: {post.post_id}")
        click.echo(f"  Time: {time}")

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@schedule.command("cancel")
@click.argument("post_id")
@click.pass_context
def schedule_cancel(ctx, post_id):
    """Cancel a scheduled post."""
    try:
        scheduler = PostScheduler()

        if scheduler.cancel_post(post_id):
            click.echo(f"[OK] Post {post_id} cancelled")
        else:
            click.echo(f"{Fore.RED}✗ Post not found or already processed{Style.RESET_ALL}")
            sys.exit(1)

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@schedule.command("clear")
@click.pass_context
def schedule_clear(ctx):
    """Clear completed posts from history."""
    try:
        scheduler = PostScheduler()
        count = scheduler.clear_completed()

        click.echo(f"[OK] Cleared {count} completed posts")

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== DAEMON COMMANDS ==============

@cli.group()
def daemon():
    """Scheduler daemon management."""
    pass


@daemon.command("start")
@click.option("--interval", "-i", default=60, help="Check interval in seconds")
@click.pass_context
def daemon_start(ctx, interval):
    """Start the scheduler daemon."""
    import json

    try:
        scheduler = PostScheduler()

        if scheduler.is_running():
            click.echo("[WARN] Daemon already running")
            return

        scheduler.start_daemon(check_interval=interval)

        # Save daemon state
        state_file = Path("./data/daemon_state.json")
        state_file.parent.mkdir(parents=True, exist_ok=True)

        with open(state_file, "w") as f:
            json.dump({
                "running": True,
                "started_at": datetime.now().isoformat(),
                "interval": interval,
            }, f)

        click.echo(f"[OK] Scheduler daemon started")
        click.echo(f"  Checking every {interval} seconds")
        click.echo("\nNote: Keep this terminal open for scheduled posts to publish.")
        click.echo("Press Ctrl+C to stop.\n")

        # Keep running
        try:
            while scheduler.is_running():
                time.sleep(1)
        except KeyboardInterrupt:
            scheduler.stop_daemon()
            click.echo("\n[OK] Daemon stopped")

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@daemon.command("stop")
@click.pass_context
def daemon_stop(ctx):
    """Stop the scheduler daemon."""
    import json

    try:
        scheduler = PostScheduler()
        scheduler.stop_daemon()

        # Update state file
        state_file = Path("./data/daemon_state.json")
        if state_file.exists():
            with open(state_file, "w") as f:
                json.dump({
                    "running": False,
                    "stopped_at": datetime.now().isoformat(),
                }, f)

        click.echo(f"[OK] Scheduler daemon stopped")

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


@daemon.command("status")
@click.pass_context
def daemon_status(ctx):
    """Check daemon status."""
    import json

    try:
        scheduler = PostScheduler()
        status = scheduler.get_status()

        # Check state file
        state_file = Path("./data/daemon_state.json")
        daemon_running = False
        if state_file.exists():
            with open(state_file) as f:
                state = json.load(f)
                daemon_running = state.get("running", False)

        click.echo(f"\nScheduler Daemon Status\n")
        click.echo(f"  Running: {'Yes' if status['running'] else 'No'}")
        click.echo(f"  Pending Posts: {status['pending_posts']}")
        click.echo(f"  Published: {status['published_posts']}")
        click.echo(f"  Failed: {status['failed_posts']}")

        if status.get("next_post"):
            next_post = status["next_post"]
            click.echo(f"\n  Next Post:")
            click.echo(f"    ID: {next_post['post_id']}")
            click.echo(f"    Platform: {next_post['platform']}")
            click.echo(f"    Scheduled: {next_post['scheduled_time']}")

    except Exception as e:
        click.echo(f"{Fore.RED}✗ Failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# ============== HEALTH COMMANDS ==============

@cli.command()
@click.option("--watch", "-w", is_flag=True, help="Continuous monitoring mode")
@click.option("--interval", "-i", default=300, help="Watch interval in seconds")
@click.pass_context
def health(ctx, watch, interval):
    """Run health checks."""
    try:
        checker = HealthChecker()

        if watch:
            checker.watch(interval=interval)
        else:
            results = checker.run_all_checks()
            checker.print_status(results)

            if results["overall_status"] != "healthy":
                sys.exit(1)

    except MetaAPIError as e:
        click.echo(f"{Fore.RED}✗ Health check failed: {e}{Style.RESET_ALL}")
        sys.exit(1)


# Import time for daemon
import time

if __name__ == "__main__":
    cli()
