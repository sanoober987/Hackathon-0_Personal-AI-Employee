# Gmail API Setup Guide

**Status:** ⚠️ **CREDENTIALS FILE MISSING**

The `crendentials.json` file is required for Gmail API authentication.

---

## Quick Fix: Get Gmail API Credentials

### Step 1: Go to Google Cloud Console

1. Open: https://console.cloud.google.com/
2. Sign in with your Google account
3. Create a **NEW PROJECT** (or select existing)
   - Project name: `AI-Employee-FTE` (or any name)

### Step 2: Enable Gmail API

1. In the Google Cloud Console, go to **APIs & Services** → **Library**
2. Search for "Gmail API"
3. Click on **Gmail API**
4. Click **ENABLE**

### Step 3: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **+ CREATE CREDENTIALS** → **OAuth client ID**
3. If prompted, configure **OAuth consent screen**:
   - User Type: **External**
   - App name: `AI Employee FTE`
   - User support email: Your email
   - Developer contact: Your email
   - Click **SAVE AND CONTINUE**
   - Scopes: Skip this step
   - Test users: Add your Google email address
   - Click **SAVE AND CONTINUE**

4. Back to **Create OAuth Client ID**:
   - Application type: **Desktop app**
   - Name: `AI Employee Gmail`
   - Click **CREATE**

### Step 4: Download Credentials

1. A popup will show your **Client ID** and **Client Secret**
2. Click **DOWNLOAD JSON**
3. Save the file as `crendentials.json` (yes, with the 'n' - this is the expected name)
4. Place it in the project root:
   ```
   C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE\crendentials.json
   ```

---

## After Downloading Credentials

### 1. Verify File Exists

```powershell
dir crendentials.json
```

Expected output:
```
    Directory: C:\Users\Z.H\Documents\GitHub\Personal-Employee-FTE

Mode                 LastWriteDate         Length Name
----                 -------------         ------ ----
-a----         3/11/2026                  1,xxx  crendentials.json
```

### 2. Run Authentication

```powershell
python authenticate_gmail.py
```

**What happens:**
1. Browser opens automatically
2. Sign in to your Google account
3. Grant Gmail API permissions
4. Redirected to success page
5. `token.json` is created

### 3. Test Gmail Watcher

```powershell
python watchers\gmail_watcher.py AI_Employee_Vault
```

---

## Troubleshooting

### Error: "The redirect URI doesn't match"

**Fix:** Add redirect URI in Google Cloud Console
1. Go to **APIs & Services** → **Credentials**
2. Edit your OAuth client
3. Add **Authorized redirect URIs**:
   - `http://localhost`
   - `http://localhost:8080`
   - `http://127.0.0.1`
   - `http://127.0.0.1:8080`

### Error: "Access blocked: This app's request is invalid"

**Fix:** Make sure you selected **Desktop app** as application type, not Web application.

### Error: "Gmail API not enabled"

**Fix:** 
1. Go to **APIs & Services** → **Library**
2. Search "Gmail API"
3. Click **ENABLE**

### Browser Doesn't Open

**Manual authentication:**
1. Run the script
2. Copy the URL shown in terminal
3. Paste into browser manually
4. Complete authentication
5. Copy the authorization code
6. Paste back in terminal

---

## Security Notes

### What Permissions Are Granted?

| Scope | Permission | Why Needed |
|-------|------------|------------|
| `gmail.readonly` | Read emails | Detect new/important emails |
| `gmail.modify` | Mark as read | Mark processed emails as read |

**What we DON'T do:**
- ❌ Send emails (not yet - that requires additional MCP setup)
- ❌ Delete emails
- ❌ Access contacts
- ❌ Access drive

### Token Security

- `token.json` contains your OAuth refresh token
- **Never share this file** publicly
- Already in `.gitignore` - won't be committed
- Stored locally only

### Credentials Security

- `crendentials.json` contains your OAuth client ID/secret
- This is YOUR Google Cloud project credentials
- **Never commit to Git** (already in `.gitignore`)
- Keep it private

---

## File Reference

| File | Purpose | Status |
|------|---------|--------|
| `crendentials.json` | OAuth client credentials | ⚠️ **YOU NEED THIS** |
| `token.json` | OAuth refresh token | Generated after auth |
| `authenticate_gmail.py` | Authentication script | ✅ Created |
| `watchers/gmail_watcher.py` | Gmail monitoring | ✅ Exists |

---

## Next Steps After Authentication

### 1. Test Gmail Watcher

```powershell
# Run in foreground
python watchers\gmail_watcher.py AI_Employee_Vault

# Run in background
start /B python watchers\gmail_watcher.py AI_Employee_Vault
```

### 2. Check Logs

```powershell
Get-Content logs\gmailwatcher.log -Tail 20
```

### 3. Send Test Email

Send yourself an email marked as **Important**:
1. Compose new email
2. Click the **Important** marker (exclamation icon)
3. Send to yourself
4. Watcher should detect it within 2 minutes
5. Action file created in `AI_Employee_Vault/Needs_Action/`

### 4. Process with Qwen

```powershell
qwen "Check AI_Employee_Vault/Needs_Action for new emails and process them"
```

---

## Quick Reference

### Re-authenticate (if token expires)

```powershell
# Delete old token
del token.json

# Re-authenticate
python authenticate_gmail.py
```

### Check Token Status

```powershell
python -c "from google.oauth2.credentials import Credentials; c = Credentials.from_authorized_user_file('token.json'); print('Valid:', c.valid, 'Expired:', c.expired if c else 'No token')"
```

### View Gmail API Usage

https://console.cloud.google.com/apis/api/gmail.googleapis.com/metrics

---

**Need Help?**

1. Check Google Cloud Console: https://console.cloud.google.com/
2. Gmail API Docs: https://developers.google.com/gmail/api
3. Check logs: `logs\gmailwatcher.log`

---

*Last Updated: 2026-03-11*
