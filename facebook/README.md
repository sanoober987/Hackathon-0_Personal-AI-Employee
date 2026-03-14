# Facebook Watcher Setup Guide

**Purpose:** Docker-based Facebook watcher that monitors your Facebook Page for new posts, messages, and engagement.

---

## Quick Start

### 1. Verify Credentials

Your Facebook credentials are already configured in `.env`:
- ✅ App ID
- ✅ App Secret  
- ✅ Page ID
- ✅ Access Token

### 2. Start Docker Compose

```bash
cd facebook
docker compose up -d
```

### 3. View Logs

```bash
docker compose logs -f facebook-watcher
```

### 4. Stop Services

```bash
docker compose down
```

---

## Architecture

```
┌─────────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Facebook Watcher   │────▶│      Redis       │────▶│   AI Employee Vault │
│  (Python Script)    │     │  (State Store)   │     │   (Markdown Files)  │
└─────────────────────┘     └──────────────────┘     └─────────────────────┘
         │                          │                        │
         ▼                          ▼                        ▼
   Facebook Graph API         Processed IDs           /Inbox
   - Posts                    - Posts                 /Needs_Action
   - Messages                 - Messages              /Done
   - Insights                                         /Briefings
```

---

## What It Does

### Monitors
- **New Posts:** Detects posts from the last 24 hours
- **Messages:** New conversations and replies
- **Insights:** Daily metrics (impressions, engagement, likes, followers)

### Creates Action Files
When activity is detected, creates `.md` files in `AI_Employee_Vault/Needs_Action/`:

```markdown
---
type: facebook_post
source: facebook
platform: Facebook Graph API
created: 2026-03-11T10:30:00
status: pending
priority: normal
---

# Facebook Post Alert

## Details
- **Post ID:** 123456789_987654321
- **Message:** Check out our latest product...
- **Link:** https://facebook.com/...
- **Reactions:** 45
- **Comments:** 12

## Suggested Actions
- [ ] Review post engagement
- [ ] Respond to comments if needed
- [ ] Update CEO briefing
```

---

## Configuration

### Environment Variables (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `FACEBOOK_APP_ID` | Facebook App ID | Required |
| `FACEBOOK_APP_SECRET` | App Secret | Required |
| `FACEBOOK_PAGE_ID` | Page ID to monitor | Required |
| `FACEBOOK_ACCESS_TOKEN` | Long-lived access token | Required |
| `FACEBOOK_API_VERSION` | API version | v18.0 |
| `FACEBOOK_CHECK_INTERVAL` | Check frequency (minutes) | 15 |
| `REDIS_HOST` | Redis hostname | redis |
| `REDIS_PORT` | Redis port | 6379 |

---

## Docker Commands

### Start (Detached Mode)
```bash
docker compose up -d
```

### View Logs
```bash
# All services
docker compose logs -f

# Facebook watcher only
docker compose logs -f facebook-watcher

# Redis only
docker compose logs -f redis
```

### Restart
```bash
docker compose restart facebook-watcher
```

### Stop
```bash
docker compose down
```

### Stop and Remove Volumes
```bash
docker compose down -v  # Removes Redis data
```

### Rebuild After Changes
```bash
docker compose up -d --build
```

---

## File Structure

```
facebook/
├── docker-compose.yml      # Docker services configuration
├── Dockerfile              # Facebook watcher container
├── requirements.txt        # Python dependencies
├── facebook_watcher.py     # Main watcher script
├── SETUP.md                # Facebook API setup guide
└── README.md               # This file
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs facebook-watcher

# Verify .env file exists
docker compose config
```

### Facebook API Errors

**Error: Invalid Access Token**
```bash
# Token expired - generate new long-lived token
# See SETUP.md for instructions
```

**Error: Missing Permissions**
```bash
# Go to Facebook App Dashboard
# Request missing permissions
# Re-generate Page Access Token
```

### Redis Connection Issues

```bash
# Check Redis is running
docker compose ps

# Test Redis connection
docker exec -it ai_employee_redis redis-cli ping
# Expected: PONG
```

### View Processed Items

```bash
# Connect to Redis
docker exec -it ai_employee_redis redis-cli

# Check processed posts
SMEMBERS fb_processed_posts

# Check processed messages
SMEMBERS fb_processed_messages

# Exit
EXIT
```

### Clear Processed Cache

```bash
docker exec -it ai_employee_redis redis-cli
DEL fb_processed_posts
DEL fb_processed_messages
```

---

## Integration with Qwen Code

The Facebook watcher creates `.md` files that Qwen can process:

1. **Autonomous Processing:**
   ```bash
   /ralph-loop "Process all Facebook files in /Needs_Action"
   ```

2. **CEO Briefing:**
   - Qwen reads insight files from `/Inbox`
   - Includes engagement metrics in weekly report

3. **Human-in-the-Loop:**
   - Sensitive actions go to `/Pending_Approval`
   - Move to `/Approved` to execute

---

## Security

- ✅ Tokens stored in `.env` (gitignored)
- ✅ Redis for state persistence
- ✅ Long-lived tokens (60 days validity)
- ✅ No credentials in code
- ✅ Container isolation

---

## Next Steps

1. **Start the watcher:**
   ```bash
   cd facebook
   docker compose up -d
   ```

2. **Verify it's working:**
   ```bash
   docker compose logs -f
   ```

3. **Check for created files:**
   ```bash
   ls -la ../AI_Employee_Vault/Needs_Action/
   ```

4. **Integrate with Qwen:**
   - Ask Qwen to process new Facebook action files
   - Include metrics in CEO briefing

---

## Resources

- [Facebook Graph API Docs](https://developers.facebook.com/docs/graph-api)
- [Docker Compose Reference](https://docs.docker.com/compose/)
- [Redis Documentation](https://redis.io/docs/)

---

*Last Updated: 2026-03-11*
