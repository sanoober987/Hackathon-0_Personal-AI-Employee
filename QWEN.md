# Personal AI Employee (Digital FTE)

## Project Overview

This repository contains the architectural blueprint and implementation for a **Digital FTE (Full-Time Equivalent)** — an autonomous AI agent that manages personal and business affairs 24/7. The project transforms the concept of a "Personal AI Employee" into reality using **Qwen Code** as the reasoning engine and **Obsidian** as the knowledge dashboard.

**Core Philosophy:** Local-first, agent-driven, human-in-the-loop automation.

**Key Innovation:** The "Monday Morning CEO Briefing" — where the AI autonomously audits bank transactions and tasks to report revenue and bottlenecks, transforming the AI from a chatbot into a proactive business partner.

## Architecture

### The Stack

| Component | Role | Technology |
|-----------|------|------------|
| **The Brain** | Reasoning engine | Qwen Code |
| **The Memory/GUI** | Dashboard & long-term memory | Obsidian (Markdown) |
| **The Senses** | Watchers for Gmail, WhatsApp, filesystem | Python scripts |
| **The Hands** | External actions (email, browser, payments) | MCP Servers |

### Core Patterns

1. **Watcher Architecture:** Lightweight Python scripts monitor inputs and create actionable `.md` files in `/Needs_Action` folders
2. **Ralph Wiggum Loop:** A Stop hook pattern that keeps Qwen iterating until multi-step tasks are complete
3. **Human-in-the-Loop (HITL):** Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
4. **File-Based Orchestration:** Agents communicate by writing/reading markdown files

## Project Structure

```
Personal-Employee-FTE/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main blueprint
├── skills-lock.json          # Qwen skills configuration
├── .qwen/skills/             # Installed agent skills
│   └── browsing-with-playwright/
│       ├── SKILL.md          # Playwright MCP skill documentation
│       ├── references/
│       │   └── playwright-tools.md  # Complete MCP tool reference
│       └── scripts/
│           ├── mcp-client.py    # MCP client for calling Playwright
│           ├── start-server.sh  # Start Playwright MCP server
│           ├── stop-server.sh   # Stop Playwright MCP server
│           └── verify.py        # Server verification script
└── QWEN.md                   # This file
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Qwen Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers & automation |
| GitHub Desktop | Latest | Version control |

### Playwright MCP Setup

```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop the server (closes browser first)
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### Using Playwright MCP

```bash
# Navigate to a URL
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_navigate \
  -p '{"url": "https://example.com"}'

# Get page snapshot (for finding element refs)
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_snapshot -p '{}'

# Click an element
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_click \
  -p '{"element": "Submit button", "ref": "e42"}'

# Type text
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_type \
  -p '{"element": "Search input", "ref": "e15", "text": "hello world", "submit": true}'
```

### Ralph Wiggum Loop (Autonomous Task Execution)

```bash
# Start a Ralph loop for autonomous task completion
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Development Conventions

### Folder Structure (Obsidian Vault)

```
Vault/
├── Inbox/                 # Raw incoming items
├── Needs_Action/          # Items requiring processing
├── In_Progress/<agent>/   # Items being processed (claim-by-move rule)
├── Pending_Approval/      # Awaiting human approval
├── Approved/              # Approved actions ready to execute
├── Rejected/              # Rejected actions
├── Done/                  # Completed tasks
├── Plans/                 # Generated plans (Plan.md)
├── Briefings/             # CEO briefings
├── Accounting/            # Bank transactions, invoices
└── Business_Goals.md      # Q1/Q2 objectives and metrics
```

### Agent Skill Implementation

All AI functionality should be implemented as [Agent Skills](https://qwen.com/docs/agents-and-tools/agent-skills/overview). Skills are stored in `.qwen/skills/` and registered via `skills-lock.json`.

### Human-in-the-Loop Pattern

For sensitive actions (payments, sending emails), Qwen writes an approval request file:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Key Features

### Watcher Scripts

Lightweight Python scripts that monitor:
- **Gmail:** Unread/important emails → `/Needs_Action/EMAIL_<id>.md`
- **WhatsApp:** Messages with keywords (urgent, invoice, payment) → `/Needs_Action/`
- **Filesystem:** New files in drop folders → `/Needs_Action/`

### CEO Briefing (Scheduled Audit)

Weekly automated report covering:
- Revenue (this week, MTD, trend)
- Completed tasks
- Bottlenecks (expected vs actual duration)
- Proactive suggestions (cost optimization, unused subscriptions)

### Tiered Achievement Levels

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian vault, 1 watcher, Qwen reading/writing |
| **Silver** | 20-30 hrs | 2+ watchers, Plan.md, 1 MCP server, HITL workflow |
| **Gold** | 40+ hrs | Full integration, Odoo MCP, Ralph Wiggum loop, audit logging |

## Troubleshooting

### Playwright MCP Server Issues

```bash
# Check if server is running
pgrep -f "@playwright/mcp"

# Restart server
bash scripts/stop-server.sh && bash scripts/start-server.sh

# Verify
python3 scripts/verify.py
```

### Common Issues

| Issue | Solution |
|-------|----------|
| Element not found | Run `browser_snapshot` first to get current refs |
| Click fails | Try `browser_hover` first, then click |
| Form not submitting | Use `"submit": true` with `browser_type` |
| Server not responding | Stop and restart the server |

## Resources

- [Qwen Code Documentation](https://qwen.com/docs/qwen-code)
- [Agent Skills Overview](https://qwen.com/docs/agents-and-tools/agent-skills/overview)
- [MCP Servers](https://github.com/qwen-code/qwen-code/tree/main/.qwen/plugins)
- [Ralph Wiggum Pattern](https://github.com/qwen-code/qwen-code/tree/main/.qwen/plugins/ralph-wiggum)
- [Playwright MCP](https://www.npmjs.com/package/@playwright/mcp)

## Community

**Weekly Research Meeting:** Wednesdays at 10:00 PM PKT on Zoom
- Meeting ID: 871 8870 7642
- Passcode: 744832
- [YouTube Archive](https://www.youtube.com/@panaversity)
