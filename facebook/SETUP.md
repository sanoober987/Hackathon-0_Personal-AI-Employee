# Facebook Graph API Setup Guide

**Purpose:** Connect to Facebook Pages using the official Graph API instead of browser automation.

---

## Prerequisites

1. A Facebook Business Account
2. A Facebook Page (you must be an admin)
3. A Facebook App

---

## Step 1: Create a Facebook App

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Click **My Apps** → **Create App**
3. Select **Business** as the app type
4. Fill in:
   - **App Name:** AI Employee FTE
   - **App Contact Email:** your email
   - **Business Account:** Select or create
5. Click **Create App**

---

## Step 2: Configure App Permissions

1. In App Dashboard, go to **App Review** → **Permissions and Features**
2. Add these permissions:
   - `pages_manage_posts` - Create posts on Pages
   - `pages_read_engagement` - Read Page engagement
   - `pages_read_user_content` - Read Page content
   - `publish_to_groups` - Post to Groups (optional)

3. For each permission, click **Add** and provide:
   - Purpose: "Automated business posting and engagement tracking"
   - Data Use Checkup: Complete the checklist

---

## Step 3: Get Page Access Token

### Option A: Graph API Explorer (Quick Setup)

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app from dropdown
3. Click **Get Token** → **Get Page Access Token**
4. Select your Page
5. Check permissions:
   - ✅ pages_manage_posts
   - ✅ pages_read_engagement
   - ✅ pages_read_user_content
6. Click **Generate Access Token**
7. Copy the token

### Option B: Long-Lived Token (Recommended)

1. Get short-lived token from Graph API Explorer
2. Exchange for long-lived token (valid 60 days):

```bash
curl -G -D - "https://graph.facebook.com/v18.0/oauth/access_token?grant_type=fb_exchange_token&client_id={app-id}&client_secret={app-secret}&fb_exchange_token={short-lived-token}"
```

---

## Step 4: Configure Environment

Create `.env` file in project root:

```bash
# Facebook Graph API
FACEBOOK_APP_ID=your_app_id_here
FACEBOOK_APP_SECRET=your_app_secret_here
FACEBOOK_PAGE_ID=your_page_id_here
FACEBOOK_ACCESS_TOKEN=your_long_lived_token_here
FACEBOOK_API_VERSION=v18.0
```

**Note:** Add `.env` to `.gitignore` (already included)

---

## Step 5: Get Your Page ID

1. Go to your Facebook Page
2. Click **About**
3. Find **Page ID** (usually at bottom)
4. Or use Graph API:

```bash
curl "https://graph.facebook.com/v18.0/me/accounts?access_token=YOUR_TOKEN"
```

---

## Step 6: Test Connection

```bash
python watchers\test_facebook_api.py
```

Expected output:
```
✓ Connected to Facebook API
✓ Page: Your Page Name
✓ Followers: 1234
```

---

## API Endpoints Used

| Endpoint | Purpose |
|----------|---------|
| `GET /{page-id}` | Get page info |
| `GET /{page-id}/posts` | Get recent posts |
| `GET /{page-id}/insights` | Get page insights |
| `POST /{page-id}/feed` | Create post |
| `GET /{page-id}/conversations` | Get messages |

---

## Rate Limits

| Operation | Limit |
|-----------|-------|
| Read operations | 4,000 calls/hour |
| Write operations | 200 calls/hour |
| Insights | 200 calls/hour |

---

## Security Best Practices

1. **Never commit tokens** - Already in `.gitignore`
2. **Use long-lived tokens** - Valid for 60 days
3. **Rotate tokens monthly** - Set calendar reminder
4. **Limit permissions** - Only request what you need
5. **Monitor app usage** - Check App Dashboard regularly

---

## Troubleshooting

### Error: Invalid Access Token

**Solution:** Token expired. Generate new long-lived token.

### Error: Missing Permissions

**Solution:** 
1. Go to App Review
2. Request missing permissions
3. Submit for approval (if required)

### Error: Page Not Found

**Solution:** 
1. Verify Page ID is correct
2. Ensure you're admin of the Page
3. Re-generate Page Access Token

---

## Resources

- [Facebook Graph API Docs](https://developers.facebook.com/docs/graph-api)
- [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
- [Page Access Tokens](https://developers.facebook.com/docs/pages/access-tokens)
- [Facebook Marketing API](https://developers.facebook.com/docs/marketing-apis)

---

*Last Updated: 2026-03-11*
