# Command Reference Card

## ⚠️ Important: Command Syntax

This CLI uses **subcommands**, NOT flags!

| ✅ Correct | ❌ Wrong |
|------------|----------|
| `python cli.py auth setup` | `python cli.py auth --setup` |
| `python cli.py facebook post "Hello"` | `python cli.py facebook --post "Hello"` |
| `python cli.py schedule list` | `python cli.py schedule --list` |

---

## Authentication Commands

```bash
# Validate current token
python cli.py auth validate

# Refresh expired token (get 60-day token)
python cli.py auth refresh

# Interactive setup wizard
python cli.py auth setup

# Check granted permissions
python cli.py auth permissions
```

---

## Configuration Commands

```bash
# Show current configuration
python cli.py config show

# Auto-discover Facebook Pages and Instagram accounts
python cli.py config auto-discover
```

---

## Facebook Commands

```bash
# Post text to Facebook
python cli.py facebook post "Your message here"

# Post image to Facebook
python cli.py facebook post-image path/to/image.jpg --caption "Amazing photo!"

# Schedule a Facebook post
python cli.py facebook post "Scheduled message" --schedule "2026-03-15T10:00:00"

# Get page information
python cli.py facebook page-info

# Get recent posts
python cli.py facebook posts --limit 5
```

---

## Instagram Commands

```bash
# Post image to Instagram
python cli.py instagram post-image path/to/image.jpg --caption "Instagram post! #hashtags"

# Post reel to Instagram
python cli.py instagram post-reel path/to/video.mp4 --caption "New reel!"

# Get account information
python cli.py instagram info

# Get recent media
python cli.py instagram media --limit 5
```

---

## Analytics Commands

```bash
# Facebook analytics (last 7 days)
python cli.py analytics facebook --days 7

# Instagram analytics (last 7 days)
python cli.py analytics instagram --days 7

# Combined analytics report
python cli.py analytics all

# Export report to file
python cli.py analytics all --export
```

---

## Schedule Commands

```bash
# List scheduled posts
python cli.py schedule list

# Show all posts (including completed)
python cli.py schedule list --all

# Schedule Facebook text post
python cli.py schedule add-facebook "Post message" --time "2026-03-15 10:00"

# Schedule Instagram image post
python cli.py schedule add-instagram path/to/image.jpg --caption "Scheduled!" --time "2026-03-15 12:00"

# Cancel a scheduled post
python cli.py schedule cancel post_12345678

# Clear completed posts from history
python cli.py schedule clear
```

---

## Daemon Commands (Auto-Publish)

```bash
# Start the scheduler daemon
python cli.py daemon start

# Start with custom check interval (30 seconds)
python cli.py daemon start --interval 30

# Stop the daemon
python cli.py daemon stop

# Check daemon status
python cli.py daemon status
```

---

## Health Check Commands

```bash
# Run health checks
python cli.py health

# Continuous monitoring (every 5 minutes)
python cli.py health --watch --interval 300

# Verbose output
python cli.py --verbose health
```

---

## General Commands

```bash
# Show all available commands
python cli.py --help

# Show command-specific help
python cli.py auth --help
python cli.py facebook --help
python cli.py instagram --help

# Enable verbose output for any command
python cli.py --verbose <command>
```

---

## Quick Start Checklist

```bash
# 1. Validate token
python cli.py auth validate

# 2. Check permissions
python cli.py auth permissions

# 3. Auto-discover accounts
python cli.py config auto-discover

# 4. Check system health
python cli.py health

# 5. Post your first message!
python cli.py facebook post "Hello from automation!"
```

---

## Common Options

| Option | Description | Example |
|--------|-------------|---------|
| `--caption, -c` | Add caption to post | `--caption "Nice photo!"` |
| `--days, -d` | Number of days for analytics | `--days 7` |
| `--limit, -l` | Limit results | `--limit 10` |
| `--time, -t` | Schedule time (ISO 8601) | `--time "2026-03-15 10:00"` |
| `--schedule` | Schedule post | `--schedule "2026-03-15T10:00:00"` |
| `--export, -e` | Export report | `--export` |
| `--all, -a` | Include all items | `--all` |
| `--interval, -i` | Daemon check interval | `--interval 60` |
| `--verbose, -v` | Verbose output | `-v` |

---

## Time Format

For scheduling, use ISO 8601 format:

```bash
# These all work:
--time "2026-03-15 10:00"
--time "2026-03-15T10:00:00"
--schedule "2026-03-15T10:00:00Z"
```

---

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Error (token invalid, permission denied, etc.) |

---

## Need Help?

```bash
# General help
python cli.py --help

# Command help
python cli.py <command> --help
python cli.py facebook --help
python cli.py schedule --help
```
