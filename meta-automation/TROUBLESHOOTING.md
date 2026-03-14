# Meta Graph API Automation - Troubleshooting Guide

## Quick Reference

| Problem | Solution |
|---------|----------|
| Token expired | `python cli.py auth --refresh` |
| Permission denied | Re-authorize with required permissions |
| Instagram not found | Connect IG to Facebook Page |
| Rate limit exceeded | Wait and retry |
| Media upload fails | Check file format and URL accessibility |

---

## Authentication Issues

### Token Expired Error

**Error Message:**
```
[190] Invalid OAuth access token
```

**Solution:**

1. Refresh the token:
   ```bash
   python cli.py auth --refresh
   ```

2. If refresh fails, get a new token:
   - Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
   - Select your app
   - Click "Get Token" → "Get User Access Token"
   - Select all required permissions
   - Copy the token to your `.env` file

### Permission Denied

**Error Message:**
```
[200] Permission denied
```

**Solution:**

1. Check current permissions:
   ```bash
   python cli.py auth --permissions
   ```

2. Required permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`
   - `instagram_basic`
   - `instagram_content_publish`
   - `instagram_manage_insights`

3. Generate new token with missing permissions via Graph API Explorer

4. For production apps, submit for App Review

### OAuthException

**Error Message:**
```
OAuthException: Error validating access token
```

**Solution:**

1. Verify token is not expired (see Token Expired above)

2. Check app credentials in `.env`:
   ```
   META_APP_ID=your_app_id
   META_APP_SECRET=your_app_secret
   ```

3. Ensure app is not in development mode (or you're added as tester)

---

## Facebook Issues

### No Facebook Page Found

**Error Message:**
```
No Facebook Page configured
```

**Solution:**

1. Run auto-discover:
   ```bash
   python cli.py config --auto-discover
   ```

2. Manually configure:
   - Get Page ID from Facebook Page Settings
   - Add to `data/accounts.json`:
     ```json
     {
       "facebook_page_id": "YOUR_PAGE_ID"
     }
     ```

3. Ensure you have admin/access to the page

### Cannot Post to Facebook

**Error Message:**
```
Failed to create post
```

**Solution:**

1. Verify page access token:
   ```bash
   python cli.py facebook --page-info
   ```

2. Check `pages_manage_posts` permission

3. For image posts:
   - Ensure image exists at specified path
   - Image must be JPG or PNG
   - Image size < 8MB

---

## Instagram Issues

### Instagram Not Connected

**Error Message:**
```
No Instagram Business Account connected to this Facebook Page
```

**Solution:**

1. Convert Instagram to Business Account:
   - Open Instagram app
   - Settings → Account → Switch to Professional Account
   - Select "Business"

2. Connect to Facebook Page:
   - Instagram Settings → Account → Linked Accounts
   - Connect to your Facebook Page
   - OR: Facebook Page Settings → Instagram → Connect

3. Wait 5 minutes for connection to propagate

4. Run auto-discover:
   ```bash
   python cli.py config --auto-discover
   ```

### Cannot Post to Instagram

**Error Message:**
```
Media upload failed
```

**Solution:**

1. **Image Posts:**
   - Format: JPG or PNG
   - Aspect ratio: Between 1.91:1 and 4:5
   - Size: < 8MB
   - Resolution: At least 1080px wide

2. **Reels:**
   - Format: MP4
   - Aspect ratio: 9:16 (vertical)
   - Duration: 3-90 seconds
   - Size: < 4GB

3. **Media URL Accessibility:**
   - Media must be at a publicly accessible URL
   - For local files, upload to CDN first
   - Or use a service like Cloudinary, S3, etc.

### Instagram Business Account Required

**Error Message:**
```
instagram_content_publish permission requires Business account
```

**Solution:**

1. Switch to Business Account (see above)

2. Ensure Facebook Page is published (not unpublished)

3. Re-connect Instagram after switching to Business

---

## Rate Limiting

### Rate Limit Exceeded

**Error Message:**
```
[368] Rate limit exceeded
[613] Calls to this endpoint have been limited
```

**Solution:**

1. **Automatic:** System retries with exponential backoff

2. **Manual:** Wait for limit to reset
   - Typical reset: 1 hour
   - Check Graph API Explorer for remaining calls

3. **Prevention:**
   - Reduce posting frequency
   - Batch operations when possible
   - Use scheduled posts instead of immediate

---

## Media Upload Issues

### File Not Found

**Error Message:**
```
Image not found: /path/to/file.jpg
```

**Solution:**

1. Verify file exists:
   ```bash
   # Windows
   dir path\to\file.jpg
   
   # Linux/Mac
   ls -la path/to/file.jpg
   ```

2. Use absolute paths:
   ```bash
   python cli.py instagram --post-image "C:\full\path\to\image.jpg"
   ```

3. Check file permissions (readable)

### Invalid Media Format

**Error Message:**
```
Invalid image format
```

**Solution:**

1. **Facebook accepts:**
   - Images: JPG, PNG, GIF
   - Videos: MP4, MOV

2. **Instagram accepts:**
   - Images: JPG, PNG
   - Videos: MP4

3. Convert if needed:
   ```bash
   # Using PIL/Pillow
   from PIL import Image
   img = Image.open("input.gif")
   img.save("output.jpg")
   ```

### Media URL Not Accessible

**Error Message:**
```
Media URL is not accessible
```

**Solution:**

Instagram requires media to be at a public URL:

1. **Option A: Upload to CDN**
   ```python
   # Upload to S3, Cloudinary, etc.
   # Then use the public URL
   ```

2. **Option B: Use ngrok for local development**
   ```bash
   ngrok http 8000
   # Use the ngrok URL
   ```

3. **Option C: Host on web server**
   - Upload to your web server
   - Use the public URL

---

## Configuration Issues

### Missing .env File

**Error Message:**
```
ValidationError: META_APP_ID field required
```

**Solution:**

1. Copy example file:
   ```bash
   copy .env.example .env
   ```

2. Fill in your credentials:
   ```env
   META_APP_ID=your_app_id
   META_APP_SECRET=your_app_secret
   META_ACCESS_TOKEN=your_token
   ```

### Invalid JSON Configuration

**Error Message:**
```
JSONDecodeError
```

**Solution:**

1. Check `data/accounts.json` for valid JSON

2. Reset configuration:
   ```bash
   del data\accounts.json  # Windows
   rm data/accounts.json   # Linux/Mac
   python cli.py config --auto-discover
   ```

---

## Scheduler Issues

### Daemon Not Starting

**Error Message:**
```
Failed to start daemon
```

**Solution:**

1. Check if already running:
   ```bash
   python cli.py daemon --status
   ```

2. Kill existing process:
   ```bash
   # Windows
   taskkill /F /IM python.exe
   
   # Linux/Mac
   pkill -f "cli.py daemon"
   ```

3. Check data directory permissions:
   ```bash
   mkdir data
   ```

### Scheduled Posts Not Publishing

**Problem:** Posts remain in "pending" status

**Solution:**

1. Ensure daemon is running:
   ```bash
   python cli.py daemon --status
   ```

2. Check scheduled time is in the past

3. Review logs:
   ```bash
   cat logs/meta-automation-*.log
   ```

4. Manually trigger:
   ```bash
   python cli.py daemon start
   ```

---

## Logging and Debugging

### Enable Debug Mode

```bash
# Set environment variable
set LOG_LEVEL=DEBUG  # Windows
export LOG_LEVEL=DEBUG  # Linux/Mac

# Run with verbose flag
python cli.py --verbose health
```

### View Logs

```bash
# Windows
type logs\meta-automation-*.log

# Linux/Mac
cat logs/meta-automation-*.log
```

### Verbose Output

```bash
python cli.py --verbose <command>
```

---

## Common Error Codes

| Code | Meaning | Solution |
|------|---------|----------|
| 100 | Invalid request | Check parameters |
| 190 | Invalid token | Refresh token |
| 200 | Permission denied | Grant permission |
| 368 | Rate limit | Wait and retry |
| 613 | Rate limit | Wait and retry |
| 803 | Instagram not connected | Connect accounts |

---

## Getting Help

### Run Health Check

```bash
python cli.py health --verbose
```

### Check System Status

```bash
python cli.py health
python cli.py config --show
python cli.py daemon --status
```

### Verify Setup

```bash
python cli.py auth --validate
python cli.py auth --permissions
python cli.py facebook --page-info
python cli.py instagram --info
```

---

## Reset Everything

If all else fails, reset and reconfigure:

```bash
# 1. Clear configuration
del data\accounts.json
del data\scheduled_posts.json

# 2. Clear token from .env
# Edit .env and remove META_ACCESS_TOKEN

# 3. Re-run setup
python cli.py auth --setup
python cli.py config --auto-discover

# 4. Verify
python cli.py health
```

---

## Contact Support

For issues not covered here:

1. Check [Meta Developer Documentation](https://developers.facebook.com/docs/)
2. Review [Graph API Reference](https://developers.facebook.com/docs/graph-api/)
3. Check application logs in `logs/` directory
