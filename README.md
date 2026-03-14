# 🏆 Personal AI Employee FTE

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.
> **Status:** ✅ **GOLD TIER COMPLETE** (All requirements met)

This is the **Gold Tier** implementation of the Personal AI Employee hackathon - a fully autonomous AI employee that manages your personal and business affairs 24/7.

---

## Quick Navigation

- **[GOLD_TIER_STATUS.md](./GOLD_TIER_STATUS.md)** - Gold tier status report
- **[Architecture.md](./Architecture.md)** - System architecture documentation
- **[SILVER_TIER_STATUS.md](./SILVER_TIER_STATUS.md)** - Silver tier status report

---

## What's Included (All Tiers)

### ✅ Bronze Tier (Foundation)
- Obsidian vault with Dashboard.md, Company_Handbook.md, Business_Goals.md
- Basic folder structure (Inbox, Needs_Action, Done)
- File system watcher
- Qwen Code integration

### ✅ Silver Tier (Functional Assistant)
- **Multiple watchers:** Gmail, LinkedIn, WhatsApp, Filesystem
- **LinkedIn auto-posting** for business development
- **MCP servers:** Email, Social Media
- **Human-in-the-loop approval workflow**
- **Task scheduling** (PowerShell scheduler)

### ✅ Gold Tier (Autonomous Employee)
- **Odoo accounting** integration (Docker)
- **Facebook & Instagram** integration
- **Weekly CEO briefing** generator
- **Ralph Wiggum loop** for autonomous tasks
- **Audit logging** for compliance
- **Orchestrator** master process
- **Watchdog** health monitor

---

## Quick Start

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| [Qwen Code](https://qwen.com/docs/qwen-code) | Active subscription | Primary reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base & dashboard |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |
| [Node.js](https://nodejs.org/) | v24+ LTS | MCP servers |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Latest | Production deployment |

### Installation (Local Development)

```bash
# 1. Clone repository
git clone <your-repo-url>
cd Personal-Employee-FTE

# 2. Install Python dependencies
cd watchers
pip install -r requirements.txt

# 3. Install Playwright
playwright install chromium

# 4. Configure environment
cd ..
cp .env.example .env
# Edit .env with your credentials

# 5. Start Odoo (Gold Tier)
cd odoo
docker-compose up -d

# 6. Start all watchers (Windows)
cd ../scheduler
.\start_watchers.ps1
```

### Installation (Docker - Production)

```bash
# 1. Navigate to deployment directory
cd deployments/docker

# 2. Configure environment
cp ../../.env.example .env
# Edit .env with your credentials

# 3. Build and start
docker-compose up -d --build

# 4. Check status
docker-compose ps
docker-compose logs -f
```

---

## Watchers (Perception Layer)

| Watcher | Technology | Check Interval | Status |
|---------|------------|----------------|--------|
| **Gmail** | Gmail API | 2 minutes | ✅ |
| **LinkedIn** | Playwright | 5 minutes | ✅ |
| **WhatsApp** | Playwright | 30 seconds | ✅ |
| **Facebook** | Graph API | 15 minutes | ✅ |
| **Instagram** | Playwright | 5 minutes | ✅ |
| **Filesystem** | Watchdog | Real-time | ✅ |

### Example: Gmail Watcher

```bash
# First-time authentication (opens browser)
python watchers/gmail_watcher.py AI_Employee_Vault

# Start monitoring
python watchers/gmail_watcher.py AI_Employee_Vault

# Run in background (Windows)
start /B python watchers/gmail_watcher.py AI_Employee_Vault
```

### Example: Post to Social Media

```bash
# LinkedIn
python watchers/linkedin_watcher.py AI_Employee_Vault \
  --post "Excited to announce our AI Employee Gold Tier!"
```

---

## MCP Servers (Action Layer)

| MCP Server | Capabilities | Status |
|------------|--------------|--------|
| **Email MCP** | Send, draft, search emails | ✅ |
| **Social Media MCP** | Post to FB, IG, Twitter | ✅ |
| **Odoo MCP** | Invoices, payments, reports | ✅ |

---

---

## Vault Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Main status dashboard
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives & metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Pending tasks
│   ├── EMAIL_*.md           # Gmail actions
│   ├── LINKEDIN_*.md        # LinkedIn actions
│   ├── WHATSAPP_*.md        # WhatsApp actions
│   └── FILE_*.md            # File drops
├── Pending_Approval/         # Awaiting approval
├── Approved/                 # Ready to execute
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
├── Plans/                    # Generated plans
│   └── PLAN_*.md
├── Briefings/                # CEO briefings
├── Accounting/               # Financial records
└── Logs/                     # Activity logs
```

---

## Approval Workflow (Human-in-the-Loop)

For sensitive actions (payments, posts, emails):

### 1. AI Creates Approval Request

```markdown
---
type: approval_request
action: linkedin_post
content: "Business update about Gold Tier"
created: 2026-03-12T15:00:00
status: pending
---

# LinkedIn Post Approval

## Content
[Post content here]

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder.
```

### 2. Human Approves

Move file in Obsidian or File Explorer:
```
Pending_Approval/POST_001.md → Approved/POST_001.md
```

### 3. AI Executes

```bash
qwen "Check /Approved folder and execute pending actions"
```

---

## Verification

Run the comprehensive verification script:

```bash
# PowerShell (Windows)
.\verify_all_tiers.ps1
```

**Expected Output:**
```
Bronze Tier:   COMPLETE (7/7)
Silver Tier:   COMPLETE (8/8)
Gold Tier:     COMPLETE (13/13)

Total Tests:  28
Passed:       28
Failed:       0
Success Rate: 100%

🏆 GOLD TIER ACHIEVED! 🏆
```

---

## Security

### Credential Management

✅ **NEVER commit:**
- `.env` files
- `token.json` (OAuth tokens)
- `*_session/` directories
- API keys in code

✅ **ALWAYS use:**
- Environment variables
- `.env.example` as template
- External secrets manager for production

### Approval Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email replies | Known contacts | New contacts, bulk |
| Payments | < $100 expected | > $100 or new payee |
| Social posts | Scheduled | All immediate posts |

### Audit Logging

All actions logged to `logs/audit/YYYY-MM-DD.json`

---

## Monitoring

### Health Checks

```bash
# Watchdog report
python orchestrator/watchdog.py AI_Employee_Vault --report

# Docker health
docker-compose ps
docker stats

# View audit logs
cat logs/audit/$(date +%Y-%m-%d).json | jq
```

### Key Metrics

| Metric | Warning | Critical |
|--------|---------|----------|
| CPU Usage | > 70% | > 90% |
| Memory Usage | > 70% | > 90% |
| Disk Usage | > 80% | > 95% |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Watcher not creating files | Re-run authentication, check logs |
| Qwen not responding | Restart orchestrator |
| High memory usage | Reduce RALPH_MAX_ITERATIONS |
| Docker container won't start | Check logs: `docker-compose logs` |

**Full Guide:** [Architecture.md](./Architecture.md#troubleshooting)

---

## Project Structure

```
Personal-Employee-FTE/
├── .env.example                        # Environment template
├── README.md                           # This file
├── Architecture.md                     # System architecture
├── verify_all_tiers.ps1                # Verification
│
├── AI_Employee_Vault/                  # Obsidian vault
├── watchers/                           # Watchers (Perception)
├── scheduler/                          # Task scheduling
├── odoo/                               # Accounting
├── .qwen/                              # Qwen Code config
└── logs/                               # System logs
```

---

## Resources

### Documentation
- [GOLD_TIER_STATUS.md](./GOLD_TIER_STATUS.md) - Gold tier status report
- [Architecture.md](./Architecture.md) - System architecture
- [SILVER_TIER_STATUS.md](./SILVER_TIER_STATUS.md) - Silver tier status report
- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)

### External
- [Qwen Code Documentation](https://qwen.com/docs/qwen-code)
- [MCP Specification](https://modelcontextprotocol.io/)
- [Playwright Documentation](https://playwright.dev/)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)

---

## Next Steps

### Immediate
1. Re-authenticate Gmail if needed: `python authenticate_gmail.py`
2. Start all watchers: `.\scheduler\start_watchers.ps1`
3. Generate first CEO briefing: `python watchers\weekly_ceo_briefing.py AI_Employee_Vault`
4. Review audit logs: `logs/audit/`

### Enhancement
1. Add more watcher integrations
2. Customize approval thresholds
3. Expand business goals tracking
4. Improve Ralph Wiggum autonomous tasks

---

## Verification History

| Date | Tier | Status | Tests Passed |
|------|------|--------|--------------|
| 2026-03-12 | Gold | ✅ COMPLETE | 28/28 (100%) |

---

*Gold Tier - Autonomous AI Employee* 🏆

**Last Updated:** 2026-03-12
