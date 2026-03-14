# 🏆 Personal AI Employee FTE

**Tagline:** Your life and business on autopilot — local-first, agent-driven, human-in-the-loop.

**Status:** ✅ GOLD TIER COMPLETE

This repository contains the **Gold Tier implementation of the Personal AI Employee Hackathon project**.
It represents a fully autonomous AI assistant capable of managing personal and business operations using watchers, automation workflows, MCP servers, and structured knowledge management.

---

# 📌 Overview

The **Personal AI Employee** acts like a digital full-time employee that monitors communications, organizes tasks, generates plans, and executes actions with optional human approval.

The system is built using:

* Python automation scripts
* Obsidian knowledge vault
* MCP servers for actions
* Qwen Code as the reasoning engine
* Docker for deployment
* Watchers for real-time event monitoring

---

# 🥉 Bronze Tier – Foundation

The Bronze tier establishes the **basic knowledge system and task flow**.

### Features

* Obsidian vault with core documents
* `Dashboard.md`
* `Company_Handbook.md`
* `Business_Goals.md`
* Basic task folders

### Folder structure

```
AI_Employee_Vault
│
├── Dashboard.md
├── Company_Handbook.md
├── Business_Goals.md
│
├── Inbox
├── Needs_Action
└── Done
```

### Capabilities

* File system watcher
* Qwen Code reasoning integration
* Structured task processing

---

# 🥈 Silver Tier – Functional Assistant

Silver tier expands the AI into a **multi-channel digital assistant**.

### Watchers

| Watcher    | Technology | Purpose              |
| ---------- | ---------- | -------------------- |
| Gmail      | Gmail API  | Email monitoring     |
| LinkedIn   | Playwright | Social interaction   |
| WhatsApp   | Playwright | Messaging automation |
| Filesystem | Watchdog   | File monitoring      |

### Additional Features

* LinkedIn automated posting
* MCP servers for actions
* Human-in-the-loop approvals
* Scheduled automation tasks

---

# 🥇 Gold Tier – Autonomous Employee

Gold tier introduces **full operational autonomy and business integration**.

### Core Components

* Orchestrator process
* Ralph Wiggum automation loop
* Audit logging system
* Weekly CEO briefing generator
* Odoo accounting integration
* Facebook & Instagram integrations
* System watchdog monitor

### Business Automation

* Financial tracking
* Automated reports
* Social media posting
* Task orchestration

---

# 🚀 Quick Start

## Prerequisites

| Software       | Purpose             |
| -------------- | ------------------- |
| Qwen Code      | AI reasoning engine |
| Obsidian       | Knowledge base      |
| Python 3.13+   | Watchers            |
| Node.js        | MCP servers         |
| Docker Desktop | Deployment          |

---

# ⚙️ Local Installation

Clone the repository:

```bash
git clone <repo-url>
cd Personal-Employee-FTE
```

Install Python dependencies:

```bash
cd watchers
pip install -r requirements.txt
```

Install Playwright browser:

```bash
playwright install chromium
```

Configure environment:

```bash
cp .env.example .env
```

Start Odoo services:

```bash
cd odoo
docker-compose up -d
```

Start watchers:

```bash
cd ../scheduler
.\start_watchers.ps1
```

---

# 🐳 Docker Deployment

Navigate to docker deployment folder:

```bash
cd deployments/docker
```

Configure environment:

```bash
cp ../../.env.example .env
```

Build and run containers:

```bash
docker-compose up -d --build
```

Check container status:

```bash
docker-compose ps
```

---

# 👁 Watchers

Watchers continuously monitor incoming data sources.

| Watcher    | Interval   |
| ---------- | ---------- |
| Gmail      | 2 minutes  |
| LinkedIn   | 5 minutes  |
| WhatsApp   | 30 seconds |
| Facebook   | 15 minutes |
| Instagram  | 5 minutes  |
| Filesystem | Real-time  |

Example command:

```bash
python watchers/gmail_watcher.py AI_Employee_Vault
```

---

# 🔧 MCP Servers

MCP servers allow the AI to perform actions.

| Server           | Function                 |
| ---------------- | ------------------------ |
| Email MCP        | Send & search emails     |
| Social Media MCP | Post to social platforms |
| Odoo MCP         | Accounting automation    |

---

# 📁 Vault Structure

```
AI_Employee_Vault
│
├── Dashboard.md
├── Company_Handbook.md
├── Business_Goals.md
│
├── Inbox
├── Needs_Action
├── Pending_Approval
├── Approved
├── Rejected
├── Done
│
├── Plans
├── Briefings
├── Accounting
└── Logs
```

---

# 🔐 Human-in-the-Loop Approval

Sensitive actions require manual approval.

Example workflow:

1. AI creates approval request
2. Human reviews request
3. File moved to **Approved** or **Rejected**
4. AI executes approved action

---

# 🧪 Verification

Run verification script:

```bash
.\verify_all_tiers.ps1
```

Expected output:

```
Bronze Tier: COMPLETE
Silver Tier: COMPLETE
Gold Tier: COMPLETE
```

---

# 🔒 Security

Best practices:

* Never commit `.env` files
* Never commit API tokens
* Use environment variables
* Use audit logs

---

# 📊 Monitoring

System health checks:

```bash
python orchestrator/watchdog.py AI_Employee_Vault --report
```

Docker status:

```bash
docker-compose ps
```

---

# 📚 Documentation

Project documentation includes:

* Architecture overview
* Tier status reports
* Hackathon blueprint
* Deployment guides

---

# 🎯 Next Steps

Future improvements may include:

* Additional integrations
* Advanced automation workflows
* Business intelligence reports
* Extended AI task planning

---

# 🏁 Hackathon Status

| Tier   | Status     |
| ------ | ---------- |
| Bronze | ✅ Complete |
| Silver | ✅ Complete |
| Gold   | ✅ Complete |

---

**Project:** Personal AI Employee
**Hackathon:** Autonomous AI Employee Challenge

🏆 Gold Tier Implementation
