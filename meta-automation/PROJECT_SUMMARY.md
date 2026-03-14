# Meta Graph API Automation - Project Summary

## Overview

A complete, production-ready Facebook and Instagram automation system built with Python using the Meta Graph API.

---

## Project Structure

```
meta-automation/
├── config/
│   ├── __init__.py           # Package init
│   └── settings.py           # Configuration management (Pydantic)
│
├── core/
│   ├── __init__.py           # Package init
│   ├── auth.py               # Authentication & token management
│   ├── api_client.py         # Base API client with retry logic
│   └── errors.py             # Custom exceptions & error parsing
│
├── services/
│   ├── __init__.py           # Package init
│   ├── facebook.py           # Facebook posting & operations
│   ├── instagram.py          # Instagram posting & operations
│   └── analytics.py          # Analytics & insights
│
├── scheduler/
│   ├── __init__.py           # Package init
│   └── post_scheduler.py     # Scheduled posts & daemon
│
├── utils/
│   ├── __init__.py           # Package init
│   ├── logger.py             # Logging configuration
│   ├── health_check.py       # Health check system
│   └── validators.py         # Input validation
│
├── cli.py                    # Command-line interface (Click)
├── main.py                   # Main entry point
├── verify_system.py          # System verification script
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore rules
│
├── README.md                # Main documentation
├── QUICKSTART.md            # Quick start guide
├── TROUBLESHOOTING.md       # Troubleshooting guide
└── SECURITY.md              # Security best practices
```

---

## Features Implemented

### 1. Authentication Module (`core/auth.py`)
- Token validation and verification
- Token refresh (short-lived to long-lived)
- Permission checking
- App secret proof generation
- Page access token retrieval
- Interactive setup wizard

### 2. API Client (`core/api_client.py`)
- Base HTTP client for Graph API
- Automatic retry on rate limits (exponential backoff)
- Token expiration detection
- Request/response logging
- Pagination support

### 3. Error Handling (`core/errors.py`)
- Custom exception hierarchy
- Error code mapping
- Automatic error parsing
- Specific exceptions for:
  - OAuthException
  - TokenExpiredError
  - PermissionDeniedError
  - RateLimitError
  - InstagramNotConnectedError
  - MediaUploadError

### 4. Facebook Service (`services/facebook.py`)
- Text posts
- Image posts
- Video posts
- Link sharing
- Scheduled posts
- Page information retrieval
- Insights/analytics
- Post management (get, delete)
- Scheduled post management

### 5. Instagram Service (`services/instagram.py`)
- Image posts
- Reels (video posts)
- Carousel posts (multiple media)
- Account information
- Insights/analytics
- Media library management
- Stories retrieval

### 6. Analytics Service (`services/analytics.py`)
- Facebook analytics
- Instagram analytics
- Combined cross-platform reports
- Engagement reports
- Audience reports
- Export to JSON/Markdown

### 7. Post Scheduler (`scheduler/post_scheduler.py`)
- Schedule posts for future publishing
- Persistent storage (JSON)
- Background daemon for auto-publishing
- Post queue management
- Support for all post types

### 8. Health Check System (`utils/health_check.py`)
- Token validity check
- Facebook connection check
- Instagram connection check
- Permission verification
- Storage availability check
- Continuous monitoring mode

### 9. CLI Interface (`cli.py`)
Complete command-line interface with:
- `auth` - Token management
- `config` - Configuration
- `facebook` - Facebook operations
- `instagram` - Instagram operations
- `analytics` - Analytics and reports
- `schedule` - Scheduled posts
- `daemon` - Scheduler daemon
- `health` - Health checks

---

## Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
copy .env.example .env
# Edit .env with your Meta credentials
```

### 3. Verify Installation
```bash
python verify_system.py
```

### 4. Run Setup
```bash
python cli.py auth --setup
python cli.py config --auto-discover
```

---

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `META_APP_ID` | Meta App ID | Yes |
| `META_APP_SECRET` | Meta App Secret | Yes |
| `META_ACCESS_TOKEN` | Long-lived Access Token | Yes |
| `META_REDIRECT_URI` | OAuth Redirect URI | No |
| `LOG_LEVEL` | Logging level | No |
| `DATA_DIR` | Data directory path | No |

---

## CLI Commands Reference

### Authentication
```bash
python cli.py auth --validate      # Validate token
python cli.py auth --refresh       # Refresh token
python cli.py auth --setup         # Interactive setup
python cli.py auth --permissions   # Check permissions
```

### Configuration
```bash
python cli.py config --show        # Show config
python cli.py config --auto-discover  # Auto-discover
```

### Facebook
```bash
python cli.py facebook --post "Message"
python cli.py facebook --post-image path.jpg --caption "Caption"
python cli.py facebook --page-info
python cli.py facebook --posts --limit 5
```

### Instagram
```bash
python cli.py instagram --post-image path.jpg --caption "Caption"
python cli.py instagram --post-reel video.mp4 --caption "Caption"
python cli.py instagram --info
python cli.py instagram --media --limit 5
```

### Analytics
```bash
python cli.py analytics --facebook --days 7
python cli.py analytics --instagram --days 7
python cli.py analytics --all --export
```

### Scheduling
```bash
python cli.py schedule --list
python cli.py schedule --add-facebook "Message" --time "2026-03-15 10:00"
python cli.py schedule --add-instagram image.jpg --time "2026-03-15 12:00"
python cli.py schedule --cancel <post_id>
python cli.py daemon start
python cli.py daemon status
python cli.py daemon stop
```

### Health
```bash
python cli.py health
python cli.py health --watch --interval 300
```

---

## API Endpoints Used

### Facebook Graph API
- `GET /me` - User info
- `GET /me/accounts` - List pages
- `GET /{page-id}` - Page details
- `POST /{page-id}/feed` - Create post
- `POST /{page-id}/photos` - Upload photo
- `POST /{page-id}/videos` - Upload video
- `GET /{page-id}/insights` - Page analytics
- `GET /{page-id}/feed` - Get posts
- `GET /{page-id}/scheduled_posts` - Scheduled posts

### Instagram Graph API
- `GET /{page-id}/instagram_business_account` - Get IG account
- `GET /{ig-account-id}` - Account details
- `POST /{ig-account-id}/media` - Create media container
- `POST /{ig-account-id}/media_publish` - Publish media
- `GET /{ig-account-id}/insights` - Account analytics
- `GET /{ig-account-id}/media` - Get media
- `GET /{ig-account-id}/stories` - Get stories

---

## Error Handling

The system automatically handles:

| Error Type | Auto-Recovery |
|------------|---------------|
| Token Expired (190) | Attempt refresh |
| Rate Limit (368, 613) | Retry with backoff |
| Permission Denied (200) | Alert user |
| Invalid Request (100) | Log details |
| Instagram Not Connected (803) | Guide to connect |

---

## Security Features

1. **App Secret Proof** - HMAC-SHA256 for all requests
2. **Environment Variables** - Credentials stored securely
3. **Token Management** - Auto-refresh before expiration
4. **Minimal Permissions** - Request only required scopes
5. **HTTPS Only** - All API calls encrypted
6. **Rate Limiting** - Built-in retry with backoff
7. **Audit Logging** - All operations logged

---

## Testing Results

```
System Verification:
[OK] Python version: 3.13.2
[OK] All dependencies installed
[OK] All modules loaded
[OK] Data directory ready
[OK] Logs directory ready
```

Note: Token validation requires actual Meta credentials.

---

## Next Steps for Users

1. **Get Meta Credentials:**
   - Create Meta Developer account
   - Create app at developers.facebook.com
   - Get App ID and Secret
   - Generate access token with permissions

2. **Configure:**
   - Edit `.env` with credentials
   - Run `python cli.py auth --setup`
   - Run `python cli.py config --auto-discover`

3. **Start Using:**
   - Post to Facebook: `python cli.py facebook --post "Hello!"`
   - Post to Instagram: `python cli.py instagram --post-image img.jpg`
   - Check analytics: `python cli.py analytics --all`

---

## Support Resources

- **Quick Start:** QUICKSTART.md
- **Full Documentation:** README.md
- **Troubleshooting:** TROUBLESHOOTING.md
- **Security Guide:** SECURITY.md
- **Meta Docs:** https://developers.facebook.com/docs/

---

## License

MIT License - Free for personal and commercial use.

---

## Version

**Version:** 1.0.0  
**Python:** 3.9+  
**Meta Graph API:** v21.0
