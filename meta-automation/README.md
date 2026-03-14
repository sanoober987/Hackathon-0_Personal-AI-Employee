# Meta Graph API Automation System

A production-ready Facebook and Instagram automation system using the Meta Graph API.

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy environment template
copy .env.example .env

# 3. Edit .env with your Meta credentials

# 4. Verify installation
python verify_system.py

# 5. Run setup wizard
python cli.py auth --setup

# 6. Auto-discover accounts
python cli.py config --auto-discover

# 7. Check health
python cli.py health
```

## Features

- ✅ Automatic Facebook & Instagram Graph API configuration
- ✅ Token management with auto-refresh logic
- ✅ Facebook Page posting (text, images, videos)
- ✅ Instagram Business posting (images, reels, carousels)
- ✅ Analytics and insights retrieval
- ✅ Scheduled posts with daemon
- ✅ Health check system
- ✅ Comprehensive error handling and retry logic
- ✅ CLI interface for all operations

## Project Structure

```
meta-automation/
├── config/
│   ├── __init__.py
│   └── settings.py          # Configuration management
├── core/
│   ├── __init__.py
│   ├── auth.py              # Authentication & token management
│   ├── api_client.py        # Base API client with retry logic
│   └── errors.py            # Custom exceptions
├── services/
│   ├── __init__.py
│   ├── facebook.py          # Facebook posting & operations
│   ├── instagram.py         # Instagram posting & operations
│   └── analytics.py         # Analytics & insights
├── scheduler/
│   ├── __init__.py
│   └── post_scheduler.py    # Scheduled posts management
├── utils/
│   ├── __init__.py
│   ├── logger.py            # Logging configuration
│   ├── health_check.py      # Health check system
│   └── validators.py        # Input validation
├── cli.py                   # Command-line interface
├── main.py                  # Main entry point
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Installation

### Prerequisites

- Python 3.9+
- Meta Developer Account
- Facebook Business Page
- Instagram Business Account (connected to Facebook Page)

### Step 1: Clone and Setup

```bash
cd meta-automation
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Meta Developer Setup

1. Go to [Meta Developers](https://developers.facebook.com/)
2. Create a new app or select existing
3. Add **Facebook Login** and **Instagram Graph API** products
4. Configure OAuth redirect URI: `https://localhost:8000/callback`

### Step 3: Get Access Token

**Option A: Using the built-in script (Recommended)**

```bash
python cli.py auth --setup
```

**Option B: Manual Setup**

1. Generate a Long-Lived User Token via Graph API Explorer
2. Required permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `instagram_basic`
   - `instagram_content_publish`
   - `instagram_manage_insights`
   - `pages_show_list`

### Step 4: Configure Environment

```bash
copy .env.example .env
```

Edit `.env` with your credentials:

```env
META_APP_ID=your_app_id
META_APP_SECRET=your_app_secret
META_ACCESS_TOKEN=your_long_lived_token
META_REDIRECT_URI=https://localhost:8000/callback
```

### Step 5: Auto-Configuration

```bash
python cli.py config --auto-discover
```

This will automatically:
- Validate your access token
- Fetch all connected Facebook Pages
- Detect Instagram Business Accounts
- Save configuration to `config/accounts.json`

## Usage

### CLI Commands

**Important:** Commands use **subcommands** (not `--flags`). For example:
- ✅ Correct: `python cli.py facebook post "Hello"`
- ❌ Wrong: `python cli.py facebook --post "Hello"`

```bash
# Authentication
python cli.py auth validate           # Validate current token
python cli.py auth refresh            # Refresh expired token
python cli.py auth setup              # Interactive setup
python cli.py auth permissions        # Check permissions

# Configuration
python cli.py config show             # Show current config
python cli.py config auto-discover    # Auto-discover accounts

# Facebook Operations
python cli.py facebook post "Hello World!"
python cli.py facebook post-image path/to/image.jpg --caption "Amazing!"
python cli.py facebook page-info      # Show page details
python cli.py facebook posts          # Show recent posts

# Instagram Operations
python cli.py instagram post-image path/to/image.jpg --caption "Insta post!"
python cli.py instagram post-reel path/to/video.mp4 --caption "New reel!"
python cli.py instagram info          # Show account info
python cli.py instagram media         # Show recent media

# Analytics
python cli.py analytics facebook --days 7
python cli.py analytics instagram --days 7
python cli.py analytics all           # Combined report

# Scheduled Posts
python cli.py schedule list
python cli.py schedule add-facebook "Post text" --time "2026-03-15 10:00"
python cli.py schedule add-instagram path/to/image.jpg --caption "Scheduled!" --time "2026-03-15 12:00"
python cli.py schedule cancel <id>

# Health Check
python cli.py health                  # Run health check

# Daemon Mode (for scheduled posts)
python cli.py daemon start            # Start scheduler daemon
python cli.py daemon stop             # Stop scheduler daemon
python cli.py daemon status           # Check daemon status
```

### Python API Usage

```python
from core.auth import MetaAuthManager
from services.facebook import FacebookService
from services.instagram import InstagramService
from services.analytics import AnalyticsService

# Initialize
auth = MetaAuthManager()
fb = FacebookService(auth)
ig = InstagramService(auth)
analytics = AnalyticsService(auth)

# Post to Facebook
fb.post_text("Hello from automation!")
fb.post_image("path/to/image.jpg", "Check this out!")

# Post to Instagram
ig.post_image("path/to/image.jpg", "Instagram post! #tags")
ig.post_reel("path/to/video.mp4", "New reel!")

# Get Analytics
fb_insights = fb.get_insights(days=7)
ig_insights = ig.get_insights(days=7)
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `META_APP_ID` | Meta App ID | Yes |
| `META_APP_SECRET` | Meta App Secret | Yes |
| `META_ACCESS_TOKEN` | Long-lived access token | Yes |
| `META_REDIRECT_URI` | OAuth redirect URI | No |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | No |
| `DATA_DIR` | Directory for storing config/cache | No |

## Error Handling

The system automatically handles:

| Error | Auto-Recovery |
|-------|---------------|
| `OAuthException` | Token refresh attempt |
| `Invalid Token` | Alert user to re-authenticate |
| `Missing Permissions` | Detailed permission guide |
| `Rate Limiting` | Automatic retry with backoff |
| `Network Errors` | Retry with exponential backoff |

## Health Check System

Run health checks to verify system status:

```bash
python cli.py health
```

Output:
```
✓ Token Valid (expires: 2026-06-15)
✓ Facebook Page Connected (Page Name)
✓ Instagram Account Connected (@username)
✓ API Rate Limit: 95% available
✓ Storage: OK
```

## Scheduled Posts

Create `scheduled_posts.json`:

```json
{
  "posts": [
    {
      "id": "post_001",
      "platform": "facebook",
      "type": "image",
      "content": "path/to/image.jpg",
      "caption": "Scheduled post!",
      "scheduled_time": "2026-03-15T10:00:00",
      "status": "pending"
    }
  ]
}
```

Start the daemon:
```bash
python cli.py daemon start
```

## Security Best Practices

1. **Never commit `.env`** - Add to `.gitignore`
2. **Use App Secret Proof** - Enabled by default
3. **Rotate tokens regularly** - Use `auth --refresh`
4. **Limit permissions** - Request only what you need
5. **Store tokens securely** - Use encrypted storage for production
6. **Enable 2FA** - On your Meta Developer account
7. **Review app permissions** - Regularly audit in Meta Dashboard

## Troubleshooting

### Common Issues

**1. Token Expired**
```bash
python cli.py auth --refresh
```

**2. Permission Denied**
- Re-authorize with required permissions
- Check App Review status in Meta Dashboard

**3. Instagram Not Found**
- Ensure Instagram is a Business account
- Connect Instagram to Facebook Page
- Wait 5 minutes after connecting

**4. Rate Limit Exceeded**
- Wait for rate limit reset
- Reduce request frequency

### Debug Mode

```bash
set LOG_LEVEL=DEBUG  # Windows
export LOG_LEVEL=DEBUG  # Linux/Mac
python cli.py health
```

## API Reference

### Facebook Graph API Endpoints Used

- `GET /me/accounts` - List pages
- `POST /{page-id}/feed` - Post to page
- `GET /{page-id}` - Page details
- `GET /{page-id}/insights` - Page analytics

### Instagram Graph API Endpoints Used

- `GET /{page-id}/instagram_business_account` - Get IG account
- `POST /{ig-account-id}/media` - Create media container
- `POST /{ig-account-id}/media_publish` - Publish media
- `GET /{ig-account-id}/insights` - Account analytics

## License

MIT License - See LICENSE file

## Support

For issues, check the troubleshooting guide or run:
```bash
python cli.py health --verbose
```
