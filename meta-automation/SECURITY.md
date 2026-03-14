# Security Best Practices

## Overview

This document outlines security best practices for the Meta Graph API Automation System.

---

## 1. Credential Management

### Environment Variables

**DO:**
- Store credentials in `.env` file
- Add `.env` to `.gitignore`
- Use environment variables in production

```bash
# .env (NEVER commit this file)
META_APP_ID=your_app_id
META_APP_SECRET=your_app_secret
META_ACCESS_TOKEN=your_token
```

**DON'T:**
- Hardcode credentials in source code
- Commit `.env` to version control
- Share credentials via email/chat

### Token Security

1. **Use Long-Lived Tokens:**
   - Short-lived tokens expire in 1-2 hours
   - Long-lived tokens last 60 days
   - Refresh before expiration

2. **Token Rotation:**
   ```bash
   # Refresh token monthly
   python cli.py auth --refresh
   ```

3. **Minimal Permissions:**
   - Request only required permissions
   - Review permissions regularly

---

## 2. App Secret Proof

The system automatically generates app secret proof for API requests:

```python
# Automatic in MetaAPIClient
appsecret_proof = hmac.new(
    app_secret.encode(),
    access_token.encode(),
    hashlib.sha256
).hexdigest()
```

**Enable in App Settings:**
1. Go to Facebook Developer Dashboard
2. App Settings → Advanced
3. Enable "Require App Secret Proof for Server API calls"

---

## 3. Access Control

### Principle of Least Privilege

Request only necessary permissions:

| Permission | Purpose | Required |
|------------|---------|----------|
| `pages_manage_posts` | Post to Facebook | Yes |
| `pages_read_engagement` | Read insights | Yes |
| `instagram_content_publish` | Post to Instagram | Yes |
| `instagram_manage_insights` | Read analytics | Yes |

### App Review

For production use:

1. Submit app for review
2. Provide screencast demonstrating functionality
3. Wait for approval (typically 3-7 days)

---

## 4. Network Security

### HTTPS Only

All API calls use HTTPS:
```python
GRAPH_API_BASE = "https://graph.facebook.com"
```

### Rate Limiting Protection

System implements automatic retry with backoff:
```python
@retry_on_rate_limit(max_retries=3, base_delay=1.0)
def api_call():
    ...
```

---

## 5. Data Protection

### Local Storage

Sensitive data stored locally:
- `data/accounts.json` - Account IDs (non-sensitive)
- `data/scheduled_posts.json` - Post content
- `.env` - Credentials (protected)

**Recommendations:**
1. Encrypt sensitive files in production
2. Use secure file permissions
3. Regular backup of configuration

### Log Security

Logs may contain sensitive data:
```bash
# Secure log directory
chmod 700 logs/

# Regular log rotation
# Delete logs older than 30 days
```

---

## 6. Production Deployment

### Environment-Specific Configuration

```bash
# Development
cp .env.example .env.development

# Production
cp .env.example .env.production
```

### Secrets Management

For production, use:
- AWS Secrets Manager
- Azure Key Vault
- HashiCorp Vault
- Docker secrets

Example with environment injection:
```bash
# Docker
docker run -e META_ACCESS_TOKEN=$TOKEN my-app
```

### Firewall Rules

Restrict outbound access:
- Allow: `graph.facebook.com:443`
- Deny: All other outbound (if possible)

---

## 7. Monitoring and Auditing

### Enable Logging

```bash
# Set debug level
LOG_LEVEL=DEBUG

# Review logs daily
cat logs/meta-automation-*.log
```

### Health Checks

Run regular health checks:
```bash
# Daily health check (cron)
0 8 * * * python cli.py health
```

### Alert on Errors

Monitor for:
- Authentication failures
- Permission errors
- Rate limit hits
- Failed posts

---

## 8. Incident Response

### Token Compromise

If token is compromised:

1. **Immediately:**
   ```bash
   # Revoke token in Facebook Settings
   # https://www.facebook.com/settings?tab=security
   ```

2. **Generate new token:**
   ```bash
   python cli.py auth --setup
   ```

3. **Update .env with new token**

4. **Review logs for unauthorized access**

### Security Audit Checklist

- [ ] Review app permissions
- [ ] Check active sessions
- [ ] Audit log access
- [ ] Verify token expiration
- [ ] Review recent posts
- [ ] Check for unauthorized changes

---

## 9. Compliance

### GDPR Considerations

If handling EU user data:

1. **Data Minimization:**
   - Only collect necessary data
   - Delete data when no longer needed

2. **User Consent:**
   - Ensure users consent to data processing
   - Provide opt-out mechanism

3. **Data Access:**
   - Users can request their data
   - Users can request deletion

### Meta Platform Policies

Comply with:
- [Facebook Platform Terms](https://www.facebook.com/terms.php)
- [Facebook Developer Policies](https://developers.facebook.com/policy/)
- [Instagram Platform Policy](https://developers.facebook.com/policy/#instagram)

---

## 10. Security Checklist

### Before Deployment

- [ ] `.env` file not in version control
- [ ] App secret proof enabled
- [ ] Minimal permissions requested
- [ ] HTTPS enforced
- [ ] Rate limiting implemented
- [ ] Logging configured
- [ ] Backup strategy in place

### Regular Maintenance

- [ ] Monthly token refresh
- [ ] Weekly log review
- [ ] Daily health checks
- [ ] Quarterly permission audit
- [ ] Annual security review

---

## Quick Reference

### Secure Commands

```bash
# Check token status
python cli.py auth --validate

# Refresh token (do monthly)
python cli.py auth --refresh

# Check permissions
python cli.py auth --permissions

# Run health check
python cli.py health
```

### Insecure Practices to Avoid

```bash
# DON'T: Share token in command line
python cli.py --token "EAAB..."

# DON'T: Store token in code
# META_TOKEN = "EAAB..."  # NEVER!

# DON'T: Commit .env
git add .env  # NEVER!
```

---

## Resources

- [Facebook Security](https://www.facebook.com/security)
- [Meta Developer Security](https://developers.facebook.com/docs/security/)
- [OAuth 2.0 Best Practices](https://datatracker.ietf.org/doc/html/rfc6819)
