# AI Employee FTE - System Architecture

> **Version:** 1.0
> **Last Updated:** 2026-03-12
> **Status:** Gold Tier Complete

---

## Executive Summary

The AI Employee FTE (Full-Time Equivalent) is an autonomous AI agent system that manages personal and business affairs 24/7. Built on a local-first, agent-driven architecture with human-in-the-loop safeguards.

### Key Metrics

| Metric | Value |
|--------|-------|
| Availability | 168 hours/week (24/7) |
| Cost | $0-50/month (cloud VM) |
| Response Time | < 2 minutes (urgent) |
| Consistency | 99%+ |

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         AI EMPLOYEE FTE                                  │
│                      SYSTEM ARCHITECTURE                                 │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                        EXTERNAL SOURCES                                 │
├─────────────┬─────────────┬─────────────┬─────────────┬─────────────────┤
│    Gmail    │  LinkedIn   │  WhatsApp   │   Twitter   │    Files        │
│   Watcher   │   Watcher   │   Watcher   │   Watcher   │    Watcher      │
└──────┬──────┴──────┬──────┴──────┬──────┴──────┬──────┴───────┬─────────┘
       │             │             │             │              │
       ▼             ▼             ▼             ▼              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        PERCEPTION LAYER                                 │
│                         (The Senses)                                    │
│                                                                         │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐  │
│  │Gmail Watcher │ │LinkedInWatch │ │WhatsAppWatch │ │Twitter Watch │  │
│  │  (Python)    │ │  (Playwright)│ │  (Playwright)│ │  (Playwright)│  │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘  │
│  ┌──────────────┐                                                       │
│  │File Watcher  │                                                       │
│  │  (Watchdog)  │                                                       │
│  └──────────────┘                                                       │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        OBSIDIAN VAULT (Local)                           │
│                         (The Memory)                                    │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  /Inbox/  │  /Needs_Action/  │  /In_Progress/  │  /Done/         │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │  /Pending_Approval/  │  /Approved/  │  /Rejected/  │  /Plans/    │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │  Dashboard.md    │  Company_Handbook.md  │  Business_Goals.md    │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │  /Accounting/  │  /Briefings/  │  /Logs/  │  /Updates/           │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        REASONING LAYER                                  │
│                         (The Brain)                                     │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │                      QWEN CODE                                    │ │
│  │   Read → Think → Plan → Write → Request Approval → Execute        │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │                  RALPH WIGGUM HANDLER                             │ │
│  │   Autonomous multi-step task completion loop                      │ │
│  └───────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
┌────────────────────────────┐    ┌────────────────────────────────┐
│    HUMAN-IN-THE-LOOP       │    │         ACTION LAYER           │
│  ┌──────────────────────┐  │    │  ┌─────────────────────────┐   │
│  │ Review Approval Files│──┼───▶│  │    MCP SERVERS          │   │
│  │ Move: Pending→Approved│  │    │  │  ┌──────┐ ┌──────────┐  │   │
│  └──────────────────────┘  │    │  │  │Email │ │ Browser  │  │   │
│                            │    │  │  │ MCP  │ │   MCP    │  │   │
└────────────────────────────┘    │  │  └──┬───┘ └────┬─────┘  │   │
                                  │  └─────┼──────────┼────────┘   │
                                  └────────┼──────────┼────────────┘
                                           │          │
                                           ▼          ▼
                                  ┌────────────────────────────────┐
                                  │     EXTERNAL ACTIONS           │
                                  │  Send Email │ Make Payment     │
                                  │  Post Social│ Update Odoo      │
                                  └────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATION LAYER                              │
│                         (The Nervous System)                            │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │                  ORCHESTRATOR.PY                                  │ │
│  │   Master Process │ Task Management │ Folder Monitoring            │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────────────┐ │
│  │                    WATCHDOG.PY                                    │ │
│  │   Health Monitor │ Auto-Restart │ Resource Monitoring │ Alerts    │ │
│  └───────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Perception Layer (Watchers)

| Watcher | Technology | Check Interval | Output |
|---------|------------|----------------|--------|
| Gmail | Gmail API | 2 minutes | `/Needs_Action/EMAIL_*.md` |
| LinkedIn | Playwright | 5 minutes | `/Needs_Action/LINKEDIN_*.md` |
| WhatsApp | Playwright | 30 seconds | `/Needs_Action/WHATSAPP_*.md` |
| Twitter/X | Playwright | 5 minutes | `/Needs_Action/TWITTER_*.md` |
| Filesystem | Watchdog | Real-time | `/Needs_Action/FILE_*.md` |
| Facebook | Graph API | 15 minutes | `/Needs_Action/FACEBOOK_*.md` |
| Instagram | Playwright | 5 minutes | `/Needs_Action/INSTAGRAM_*.md` |

#### Base Watcher Pattern

```python
from base_watcher import BaseWatcher

class MyWatcher(BaseWatcher):
    def check_for_updates(self) -> list:
        """Return list of new items to process"""
        pass

    def create_action_file(self, item) -> Path:
        """Create .md file in Needs_Action folder"""
        pass

    def run(self):
        """Main loop"""
        while True:
            items = self.check_for_updates()
            for item in items:
                self.create_action_file(item)
            time.sleep(self.check_interval)
```

### 2. Reasoning Layer (Qwen Code)

#### Task Processing Flow

1. **Read**: Orchestrator detects file in `/Needs_Action/`
2. **Think**: Qwen reads file + Company_Handbook.md
3. **Plan**: Qwen creates `Plans/PLAN_*.md`
4. **Act**: Execute or request approval
5. **Complete**: Move to `/Done/`

#### Ralph Wiggum Loop

For multi-step tasks, the Ralph Wiggum handler keeps Qwen iterating:

```bash
python orchestrator/ralph_handler.py ./AI_Employee_Vault \
  "Process all pending emails and draft replies" \
  --max-iterations 10 \
  --completion-promise "TASK_COMPLETE"
```

### 3. Action Layer (MCP Servers)

| MCP Server | Capabilities | Approval Required |
|------------|--------------|-------------------|
| Email MCP | Send, draft, search emails | Yes (send only) |
| Social Media MCP | Post to FB, IG, Twitter | Yes (all posts) |
| Odoo MCP | Invoices, payments, reports | Yes (payments) |
| Browser MCP | Navigate, click, type | Yes (all actions) |

### 4. Orchestration Layer

#### Orchestrator Responsibilities

- Monitor `/Needs_Action/` folder
- Claim tasks (claim-by-move rule)
- Trigger Qwen reasoning
- Manage approval workflow
- Execute MCP actions
- Update Dashboard.md

#### Watchdog Responsibilities

- Monitor process health
- Auto-restart failed processes
- Resource monitoring (CPU, memory, disk)
- Alert on threshold breaches
- Generate health reports

### 5. Vault Structure

```
AI_Employee_Vault/
├── Inbox/                    # Raw incoming (auto-cleaned)
├── Needs_Action/             # Pending tasks
│   ├── EMAIL_*.md           # Gmail actions
│   ├── LINKEDIN_*.md        # LinkedIn actions
│   ├── WHATSAPP_*.md        # WhatsApp actions
│   └── FILE_*.md            # File drops
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Ready to execute
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
├── Plans/                    # Generated plans
│   └── PLAN_*.md
├── Briefings/                # CEO briefings
│   └── YYYY-MM-DD_Briefing.md
├── Accounting/               # Financial records
│   ├── Transactions/
│   └── Invoices/
├── Logs/                     # Activity logs
├── Dashboard.md              # Main status
├── Company_Handbook.md       # Rules of engagement
└── Business_Goals.md         # Objectives & metrics
```

---

## Data Flow Examples

### Example 1: Email Processing

```
1. Gmail Watcher detects new email
   ↓
2. Creates: /Needs_Action/EMAIL_*.md
   ↓
3. Orchestrator claims task → /In_Progress/orchestrator/
   ↓
4. Qwen reads email + Company_Handbook
   ↓
5. Qwen drafts reply → creates approval request
   ↓
6. Human moves file: Pending_Approval → Approved
   ↓
7. Email MCP sends reply
   ↓
8. Task moved to /Done/
   ↓
9. Audit log updated
```

### Example 2: CEO Briefing (Scheduled)

```
1. Cron triggers weekly_briefing.py (Sunday 7 AM)
   ↓
2. Briefing generator collects:
   - Revenue data (Odoo/Accounting)
   - Completed tasks (/Done/)
   - Social media metrics
   ↓
3. Generates: /Briefings/YYYY-MM-DD_Briefing.md
   ↓
4. Updates Dashboard.md
   ↓
5. Notifies user (optional)
```

---

## Security Architecture

### Credential Management

| Secret Type | Storage | Access |
|-------------|---------|--------|
| API Keys | .env (never committed) | Environment variables |
| OAuth Tokens | token.json (gitignored) | Watchers only |
| Banking Creds | External secrets manager | Odoo MCP only |
| Session Data | *_session/ (gitignored) | Browser automation |

### Approval Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Email replies | Known contacts | New contacts, bulk |
| Payments | < $100 expected | > $100 or new payee |
| Social posts | Scheduled | All immediate posts |
| File operations | Create/read | Delete/modify system |

### Audit Logging

All actions logged to `logs/audit/YYYY-MM-DD.json`:

```json
{
  "timestamp": "2026-03-12T10:30:00",
  "action_type": "email_send",
  "actor": "ai_employee",
  "target": "client@example.com",
  "parameters": {"subject": "Invoice #123"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success"
}
```

---

## Deployment Options

### Local Development

```bash
# Start all watchers
python orchestrator/watchdog.py ./AI_Employee_Vault --daemon

# Or start individually
python watchers/gmail_watcher.py ./AI_Employee_Vault &
python watchers/linkedin_watcher.py ./AI_Employee_Vault &
```

### Docker (Production)

```bash
cd deployments/docker
docker-compose up -d
```

---

## Monitoring & Observability

### Health Endpoints

| Endpoint | Port | Description |
|----------|------|-------------|
| Watchdog Report | N/A | `python watchdog.py --report` |
| Docker Health | 8080 | `docker-compose ps` |
| System Metrics | N/A | `docker stats` |

### Key Metrics

| Metric | Warning | Critical |
|--------|---------|----------|
| CPU Usage | > 70% | > 90% |
| Memory Usage | > 70% | > 90% |
| Disk Usage | > 80% | > 95% |
| Process Restarts | > 3/hour | > 5/hour |
| Task Queue | > 50 pending | > 100 pending |

### Alerting

Configure alerts in Watchdog:

```bash
# Environment variables
export CPU_ALERT_THRESHOLD=90.0
export MEMORY_ALERT_THRESHOLD=90.0
export DISK_ALERT_THRESHOLD=95.0
export WATCHDOG_MAX_RESTARTS=5
```

---

## Tier Compliance Matrix

| Feature | Bronze | Silver | Gold |
|---------|--------|--------|------|
| Obsidian Vault | ✅ | ✅ | ✅ |
| 1+ Watchers | ✅ | ✅ | ✅ |
| 2+ Watchers | - | ✅ | ✅ |
| MCP Server | - | ✅ | ✅ |
| Approval Workflow | - | ✅ | ✅ |
| Task Scheduling | - | ✅ | ✅ |
| Odoo Integration | - | - | ✅ |
| Facebook/Instagram | - | - | ✅ |
| Weekly Briefing | - | - | ✅ |
| Ralph Wiggum Loop | - | - | ✅ |
| Audit Logging | - | - | ✅ |
| Health Monitoring | - | - | ✅ |

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Watcher not creating files | Auth expired | Re-run authentication |
| Qwen not responding | Process stuck | Restart orchestrator |
| High memory usage | Too many iterations | Reduce RALPH_MAX_ITERATIONS |
| Vault sync conflicts | Concurrent writes | Use claim-by-move rule |
| MCP action fails | Credentials invalid | Check .env configuration |

### Debug Commands

```bash
# Check watcher status
python orchestrator/watchdog.py ./AI_Employee_Vault --status

# Generate health report
python orchestrator/watchdog.py ./AI_Employee_Vault --report

# View audit logs
cat logs/audit/$(date +%Y-%m-%d).json | jq

# Restart all services
docker-compose restart
```

---

## Future Enhancements

### Phase 2 (Post-Hackathon)

1. **A2A Communication**: Replace file handoffs with direct agent messaging
2. **Voice Interface**: Add voice commands for task management
3. **Mobile App**: React Native app for approvals on-the-go
4. **Advanced Analytics**: ML-powered bottleneck prediction
5. **Multi-Vault Support**: Handle multiple businesses/contexts

### Phase 3 (Production)

1. **Kubernetes Deployment**: Auto-scaling for enterprise load
2. **Multi-Tenant Support**: Serve multiple users from single deployment
3. **Plugin System**: Community-contributed watchers and MCP servers
4. **API Gateway**: REST API for external integrations

---

## References

- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code Documentation](https://qwen.com/docs/qwen-code)
- [MCP Specification](https://modelcontextprotocol.io/)
- [Playwright Documentation](https://playwright.dev/)
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)

---

*Architecture document v1.0 - Gold Tier Complete*
