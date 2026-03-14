# Quick Start Guide

Get up and running with Meta Graph API Automation in 10 minutes!

---

## Prerequisites

- Python 3.9 or higher
- Meta (Facebook) Developer Account
- Facebook Business Page
- Instagram Business Account (optional)

---

## Step 1: Install Dependencies

```bash
cd meta-automation
pip install -r requirements.txt
```

---

## Step 2: Create Meta App

1. Go to [Meta Developers](https://developers.facebook.com/)
2. Click **My Apps** → **Create App**
3. Select **Business** as app type
4. Fill in app details
5. Add products:
   - **Facebook Login**
   - **Instagram Graph API**

---

## Step 3: Get Credentials

### App ID and Secret

1. In your app dashboard, go to **Settings** → **Basic**
2. Copy **App ID** and **App Secret**

### Access Token

**Option A: Graph API Explorer (Recommended for testing)**

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app
3. Click **Get Token** → **Get User Access Token**
4. Select permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`
   - `instagram_basic`
   - `instagram_content_publish`
   - `instagram_manage_insights`
5. Click **Generate Token** and approve
6. Copy the generated token

**Option B: Long-Lived Token (Recommended for production)**

1. Generate token as above
2. Exchange for long-lived token:
   ```bash
   python cli.py auth --refresh
   ```

---

## Step 4: Configure Environment

```bash
# Copy template
copy .env.example .env

# Edit .env with your credentials
# Use notepad, VS Code, or any text editor
```

Fill in:
```env
META_APP_ID=1234567890
META_APP_SECRET=abcdef123456
META_ACCESS_TOKEN=EAAB...
META_REDIRECT_URI=https://localhost:8000/callback
```

---

## Step 5: Verify Installation

```bash
python verify_system.py
```

Expected output:
```
✓ Python version: 3.11.0
✓ All dependencies installed
✓ .env file configured
✓ All modules loaded
✓ Token valid
```

---

## Step 6: Run Setup Wizard

```bash
python cli.py auth setup
```

This will:
- Validate your token
- Check permissions
- List your Facebook Pages

---

## Step 7: Auto-Discover Accounts

```bash
python cli.py config auto-discover
```

This will:
- Find your Facebook Pages
- Detect connected Instagram accounts
- Save configuration

---

## Step 8: Check Health

```bash
python cli.py health
```

Expected output:
```
==================================================
META AUTOMATION HEALTH CHECK
==================================================

✓ Token Validity
  Status: healthy
  Message: Token valid (expires in 58 days)

✓ Facebook Connection
  Status: healthy
  Message: Connected to: My Business Page

✓ Instagram Connection
  Status: healthy
  Message: Connected to: @mybusiness

✓ Permissions
  Status: healthy
  Message: All 6 permissions granted

✓ Storage
  Status: healthy
  Message: Storage OK (100.50 GB free)

Overall: healthy (5/5 checks passed)
==================================================
```

---

## Step 9: Post to Facebook

```bash
# Text post
python cli.py facebook post "Hello from automation! 🚀"

# Image post
python cli.py facebook post-image path/to/image.jpg --caption "Amazing photo!"
```

---

## Step 10: Post to Instagram

```bash
# Image post
python cli.py instagram post-image path/to/image.jpg --caption "Instagram post! #hashtags"

# Reel
python cli.py instagram post-reel path/to/video.mp4 --caption "New reel!"
```

---

## Next Steps

### View Analytics

```bash
# Facebook analytics
python cli.py analytics facebook --days 7

# Instagram analytics
python cli.py analytics instagram --days 7

# Combined report
python cli.py analytics all --export
```

### Schedule Posts

```bash
# Schedule Facebook post
python cli.py schedule add-facebook "Scheduled post!" --time "2026-03-15 10:00"

# Schedule Instagram post
python cli.py schedule add-instagram image.jpg --caption "Scheduled!" --time "2026-03-15 12:00"

# View scheduled posts
python cli.py schedule list

# Start daemon for auto-publishing
python cli.py daemon start
```

### Get Help

```bash
# Show all commands
python cli.py --help

# Command-specific help
python cli.py facebook --help
python cli.py instagram --help
```

---

## Troubleshooting

### Token Expired

```bash
python cli.py auth refresh
```

### Permission Denied

```bash
python cli.py auth permissions
# Then regenerate token with missing permissions
```

### Instagram Not Connected

1. Convert Instagram to Business Account
2. Connect to Facebook Page in Settings
3. Run: `python cli.py config --auto-discover`

### Need More Help?

```bash
# Run detailed health check
python cli.py health --verbose

# Check troubleshooting guide
cat TROUBLESHOOTING.md
```

---

## Common Commands Reference

| Task | Command |
|------|---------|
| Validate token | `python cli.py auth --validate` |
| Refresh token | `python cli.py auth --refresh` |
| Post to Facebook | `python cli.py facebook --post "Message"` |
| Post image | `python cli.py facebook --post-image img.jpg` |
| Post to Instagram | `python cli.py instagram --post-image img.jpg` |
| View analytics | `python cli.py analytics --all` |
| Health check | `python cli.py health` |
| List scheduled | `python cli.py schedule --list` |
| Start daemon | `python cli.py daemon start` |

---

## Support

- **Documentation:** README.md
- **Troubleshooting:** TROUBLESHOOTING.md
- **Security:** SECURITY.md
- **Meta Docs:** https://developers.facebook.com/docs/
