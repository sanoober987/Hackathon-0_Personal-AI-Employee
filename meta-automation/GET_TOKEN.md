# Getting Your Meta Access Token - Step by Step

## Quick Guide

Your current access token is **invalid or expired**. Follow these steps to get a new one.

---

## Step 1: Open Graph API Explorer

Go to: **https://developers.facebook.com/tools/explorer/**

---

## Step 2: Select Your App

1. At the top, click the app dropdown
2. Select your app: `1497324505345168`
3. If you don't see your app, click "Add New App"

---

## Step 3: Generate Access Token

1. Click the **"Get Token"** button
2. Select **"Get User Access Token"**
3. A popup will appear with permissions

---

## Step 4: Select Required Permissions

Check these boxes:

### For Facebook Posting:
- [ ] `pages_manage_posts` - Post to Facebook Pages
- [ ] `pages_read_engagement` - Read page insights
- [ ] `pages_show_list` - List pages you manage

### For Instagram Posting:
- [ ] `instagram_basic` - Basic Instagram info
- [ ] `instagram_content_publish` - Post to Instagram
- [ ] `instagram_manage_insights` - Instagram analytics

Click **"Generate Token"**

---

## Step 5: Approve Permissions

1. Facebook will show a permission approval screen
2. Click **"Continue"** or **"Allow"**
3. If any permissions require app review, you'll see a warning
   - For testing, you can use the token anyway
   - For production, submit your app for review

---

## Step 6: Copy the Token

1. The token will appear in the "Access Token" field
2. It looks like: `EAAB...` (long string)
3. Click the copy icon or select and copy

---

## Step 7: Update Your .env File

1. Open: `D:\Hackathon-0\Personal-Employee-FTE\meta-automation\.env`

2. Replace the token:
   ```env
   META_ACCESS_TOKEN=<paste_your_new_token_here>
   ```

3. Save the file

---

## Step 8: Verify

Run the verification:

```bash
python verify_system.py
```

You should see:
```
[OK] Token validation
```

---

## Token Expiration

### Short-Lived Tokens
- Last: ~1-2 hours
- Good for: Testing

### Long-Lived Tokens (Recommended)
- Last: 60 days
- To get: Run `python cli.py auth refresh` after getting initial token

---

## Troubleshooting

### "App Not Found"
- Make sure you're logged into the correct Facebook account
- Ensure you're an admin/developer on the app

### "Permission Denied"
- Some permissions require app review for public use
- For testing with your own accounts, you can still use them

### "Invalid Token"
- Token may have expired - generate a new one
- Token may have been revoked - regenerate

### "Instagram Not Connected"
- Convert Instagram to Business Account
- Connect Instagram to Facebook Page in Settings

---

## Quick Reference

| Task | URL |
|------|-----|
| Graph API Explorer | https://developers.facebook.com/tools/explorer/ |
| Your Apps | https://developers.facebook.com/apps/ |
| App Dashboard | https://developers.facebook.com/apps/1497324505345168/dashboard/ |
| Access Token Debugger | https://developers.facebook.com/tools/debug/access_token/ |

---

## After Getting Token

Run these commands:

```bash
# Verify token works
python cli.py auth validate

# Get long-lived token (optional, recommended)
python cli.py auth refresh

# Auto-discover your pages and Instagram
python cli.py config auto-discover

# Check system health
python cli.py health

# Post your first message!
python cli.py facebook --post "Hello from automation!"
```
