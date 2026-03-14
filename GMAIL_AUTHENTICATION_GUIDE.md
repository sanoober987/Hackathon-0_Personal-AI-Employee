# Gmail Authentication Guide

## Quick Start

### Step 1: Run Authentication Script

```bash
cd D:\Hackathon-0\Personal-Employee-FTE
python authenticate_gmail.py
```

### Step 2: Follow OAuth Flow

1. A URL will be displayed in the terminal
2. Open the URL in your browser
3. Sign in with your Google account
4. Grant the requested permissions
5. Copy the authorization code from the redirect page
6. Paste the code back in the terminal

### Step 3: Verify Token

After successful authentication, `token.json` will be created in the project root.

---

## Manual Authentication (Alternative)

If the automatic flow fails, follow these steps:

### 1. Download Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create OAuth 2.0 Client ID
3. Application type: **Desktop app**
4. Download `credentials.json`
5. Place it in the project root: `D:\Hackathon-0\Personal-Employee-FTE\credentials.json`

### 2. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/library)
2. Search for "Gmail API"
3. Click **Enable**

### 3. Configure OAuth Consent Screen

1. Go to [OAuth Consent Screen](https://console.cloud.google.com/apis/credentials/consent)
2. Fill in required fields:
   - App name: AI Employee FTE
   - User support email: Your email
   - Developer contact: Your email
3. Add scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.modify`
4. Add test users (if in testing mode)

### 4. Run Authentication

```bash
python authenticate_gmail.py
```

---

## Run Gmail Watcher

After authentication is complete:

```bash
# Start Gmail Watcher
python watchers/gmail_watcher.py AI_Employee_Vault

# Or start in background (Windows)
start /B python watchers/gmail_watcher.py AI_Employee_Vault
```

---

## Troubleshooting

### Error: "Credentials file not found"

**Solution:** Ensure `credentials.json` exists in the project root.

```bash
dir credentials.json
```

### Error: "Token refresh failed"

**Solution:** Delete old token and re-authenticate.

```bash
del token.json
python authenticate_gmail.py
```

### Error: "Access blocked: This app's request is invalid"

**Solution:** 
1. Verify OAuth consent screen is configured
2. Ensure Gmail API is enabled
3. Check that scopes match in credentials and code

### Error: Browser doesn't open automatically

**Solution:** This is normal for console mode. Manually copy and paste the URL shown in the terminal.

---

## Token Management

### Token Location
`token.json` is stored in the project root.

### Token Expiry
- Access tokens expire after 1 hour
- Refresh tokens are used to obtain new access tokens
- Refresh tokens don't expire unless revoked

### Revoke Token
To revoke access:
1. Go to [Google Account Security](https://myaccount.google.com/permissions)
2. Find "AI Employee FTE"
3. Click **Remove Access**
4. Delete `token.json`
5. Re-authenticate

---

## Security Notes

- **Never commit** `token.json` to version control
- **Never share** your credentials or token files
- Store credentials securely
- Rotate credentials periodically
- Use test users during development

---

## Verification

After authentication, verify it works:

```bash
python test_gmail_auth.py
```

Expected output:
```
[OK] Gmail API authentication successful!
[OK] Connected as: your-email@gmail.com
[INFO] Found X unread emails
```

---

## Support

For issues:
1. Check logs: `logs/gmail_watcher.log`
2. Verify credentials are valid
3. Ensure Gmail API is enabled
4. Check OAuth consent screen configuration
