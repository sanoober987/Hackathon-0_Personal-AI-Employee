---
name: linkedin-mcp
description: |
  Model Context Protocol (MCP) skill for LinkedIn automation.
  Enables Qwen Code to post updates, monitor engagement, and track
  business opportunities on LinkedIn. Supports automated posting
  for business development and sales generation.
---

# LinkedIn MCP Skill

Automate LinkedIn posting and engagement for business development.

## Prerequisites

1. **Playwright** installed (`pip install playwright`)
2. **LinkedIn account** with business profile
3. **Qwen Code** with MCP support
4. **Browser session** (initial login required)

## Setup

### 1. Install Playwright

```bash
pip install playwright
playwright install chromium
```

### 2. First-Time LinkedIn Login

```bash
# Interactive login (opens browser)
python watchers/linkedin_watcher.py AI_Employee_Vault --login
```

This opens a browser window. Log in to your LinkedIn account. The session is saved for future use.

### 3. Configure Qwen Code

Add LinkedIn skill to your workflow:

```bash
qwen "Use linkedin-mcp skill to post a business update about our new AI Employee service"
```

## Available Actions

### Post Update

Post a status update to LinkedIn:

```bash
python watchers/linkedin_watcher.py AI_Employee_Vault --post "Excited to announce our new AI Employee service! Automate your business with intelligent agents. #AI #Automation"
```

### Monitor Engagement

Watch for notifications and engagement:

```bash
# Start LinkedIn watcher
python watchers/linkedin_watcher.py AI_Employee_Vault
```

This monitors:
- New connections
- Post likes and comments
- Business opportunities (hiring, projects)
- Engagement metrics

### Create Business Post

Qwen can create and post business content:

```bash
qwen "Create a LinkedIn post about our Bronze Tier AI Employee completion and post it"
```

## Post Content Guidelines

### Good Business Posts

```
✓ "Just completed our AI Employee Bronze Tier! Now automating file processing with Qwen Code. #AI #Automation"
✓ "Helping businesses save 85% on operational costs with autonomous agents. DM for demo. #Business #AI"
✓ "New case study: How we automated email processing with AI. Link in comments. #CaseStudy"
```

### Avoid

```
✗ Spammy content
✗ Overly promotional without value
✗ Controversial topics
✗ Personal information
```

## Workflow: Automated Business Posting

### Step 1: Create Post Content

```bash
qwen "Draft a LinkedIn post about our AI Employee Silver Tier features"
```

Qwen creates draft in `/Plans/LinkedIn_Post_Draft.md`:

```markdown
---
type: linkedin_post_draft
created: 2026-03-09
status: draft
---

# LinkedIn Post Draft

## Content
Excited to share our AI Employee Silver Tier is complete! 

Features:
✓ Gmail integration
✓ LinkedIn automation  
✓ WhatsApp monitoring
✓ Approval workflows

Ready to automate your business tasks. DM for details.

#AI #Automation #Business

## To Post
Move to /Approved/ folder or run:
python watchers/linkedin_watcher.py AI_Employee_Vault --post "[content]"
```

### Step 2: Review and Approve

Review the draft in Obsidian. Either:
- Move file to `/Approved/` for posting
- Edit content as needed

### Step 3: Post to LinkedIn

```bash
qwen "Post the approved LinkedIn content"
```

### Step 4: Log and Track

Post is logged in `/Accounting/Social_Media/LinkedIn_Post_YYYYMMDD_HHMMSS.md`

## Integration with Business Goals

### Lead Generation

```bash
qwen "Monitor LinkedIn for posts containing 'looking for AI automation' and create action files"
```

### Engagement Tracking

Action files include engagement metrics:
- Likes count
- Comments count
- Keyword matches (business opportunities)

### Weekly Summary

```bash
qwen "Create weekly LinkedIn engagement summary for Dashboard.md"
```

Updates Dashboard with:
- Posts published this week
- Total engagement (likes, comments)
- Business opportunities identified
- Connection growth

## Approval Workflow

For business posts, use approval pattern:

### Create Approval Request

```markdown
---
type: approval_request
action: linkedin_post
content: "Business update about new service"
created: 2026-03-09T15:00:00
status: pending
---

# LinkedIn Post Approval

## Content
[Post content here]

## Hashtags
#AI #Automation #Business

## To Approve
Move to /Approved folder

## To Reject
Move to /Rejected folder with reason
```

### Execute After Approval

```bash
qwen "Check /Approved for LinkedIn posts and publish them"
```

## Configuration

Create `watchers/linkedin_config.json`:

```json
{
  "vault_path": "AI_Employee_Vault",
  "session_path": "linkedin_session",
  "check_interval": 300,
  "auto_post": false,
  "require_approval": true,
  "business_keywords": ["hiring", "project", "opportunity", "looking for"],
  "default_hashtags": ["#AI", "#Automation", "#Business"],
  "post_logging": true
}
```

## Usage Examples

### Daily Business Update

```bash
qwen "Create and post a daily business update about our AI Employee progress"
```

### Respond to Opportunities

```bash
qwen "Find LinkedIn posts about 'AI automation needed' and draft responses"
```

### Track Competitor Activity

```bash
qwen "Monitor LinkedIn for competitor AI product announcements"
```

### Generate Leads

```bash
qwen "Search for posts containing 'need automation' and create lead list"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login failed | Clear session: `rm -rf linkedin_session/*` and re-login |
| Post not publishing | Ensure browser is visible (headless=False) for posting |
| Session expired | Re-run login command |
| Content not appearing | Check LinkedIn algorithm - add more engagement |

## Best Practices

1. **Post consistently** - Daily or every other day
2. **Add value** - Share insights, not just promotions
3. **Use hashtags** - 3-5 relevant hashtags per post
4. **Engage back** - Respond to comments promptly
5. **Track metrics** - Monitor which posts perform best
6. **Human approval** - Always review before posting

## Example Session

```bash
# Login first time
python watchers/linkedin_watcher.py AI_Employee_Vault --login

# Create post with Qwen
qwen "Draft a LinkedIn post about completing Silver Tier"

# Review draft in Obsidian

# Post approved content
python watchers/linkedin_watcher.py AI_Employee_Vault --post "Silver Tier complete!..."

# Start monitoring
python watchers/linkedin_watcher.py AI_Employee_Vault &
```

## Metrics to Track

| Metric | Target | Frequency |
|--------|--------|-----------|
| Posts per week | 3-5 | Weekly |
| Engagement rate | >3% | Weekly |
| New connections | 20+/week | Weekly |
| Business leads | 5+/week | Weekly |
| Response time | <2 hours | Daily |

## Integration with Other Skills

### With Gmail Watcher

```bash
qwen "Cross-reference Gmail inquiries with LinkedIn connections"
```

### With Approval Workflow

```bash
qwen "Create approval request for LinkedIn post about new client win"
```

### With Dashboard

```bash
qwen "Update Dashboard.md with LinkedIn engagement metrics"
```
