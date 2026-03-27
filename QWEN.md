# Personal AI Employee Hackathon 0

## Project Overview

This directory contains materials for **"Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026"** - a comprehensive architectural blueprint for building a "Digital FTE" (Full-Time Equivalent). The project creates a local-first, agent-driven automation system where an AI agent (powered by Qwen Code and Obsidian) proactively manages personal and business affairs 24/7.

### ✅ Bronze Tier - COMPLETED

The Bronze Tier implementation is complete and ready to use. See `AI_Employee_Vault/` for the full implementation.

**Features:**
- ✅ Obsidian vault with Dashboard.md, Company_Handbook.md, Business_Goals.md
- ✅ File System Watcher - monitors Inbox folder for new files
- ✅ Gmail Watcher - ready for integration (requires API setup)
- ✅ Qwen Code integration for processing action files
- ✅ Basic folder structure: /Inbox, /Needs_Action, /Done, /Plans, /Logs
- ✅ Orchestrator for managing watchers and processing
- ✅ Verification script for testing installation

### Core Architecture

The system follows a **Perception → Reasoning → Action** pattern:

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Perception** | Python Watcher Scripts | Monitor Gmail, WhatsApp, filesystems for triggers |
| **Memory/GUI** | Obsidian Vault | Local Markdown dashboard and long-term memory |
| **Reasoning** | Qwen Code | Primary reasoning engine |
| **Action** | MCP Servers | Model Context Protocol servers for external actions |
| **Orchestration** | Python Orchestrator | Scheduling, folder watching, process management |

### Key Concepts

- **Watchers**: Lightweight Python scripts that run continuously, monitoring various inputs and creating actionable `.md` files in a `/Needs_Action` folder
- **Human-in-the-Loop (HITL)**: File-based approval system where AI writes approval requests that require human confirmation before sensitive actions
- **Business Handover**: Autonomous audit feature that generates "Monday Morning CEO Briefing" reports

## Quick Start - Bronze Tier

### 1. Navigate to the Vault

```bash
cd F:\Hackathon_0\AI_Employee_Vault
```

### 2. Install Dependencies

```bash
cd scripts
pip install -r requirements.txt
```

### 3. Verify Installation

```bash
python verify.py
```

### 4. Open Vault in Obsidian

Open `F:\Hackathon_0\AI_Employee_Vault` as a vault in Obsidian.

### 5. Start the File System Watcher

```bash
cd scripts
python watchers/filesystem_watcher.py ..
```

### 6. Test It

Drop a file in `Inbox/` and watch an action file appear in `Needs_Action/`.

### 7. Process with Qwen Code

```bash
qwen "Check the Needs_Action folder and process all pending items"
```

## Directory Structure

```
F:\Hackathon_0/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main hackathon blueprint
├── QWEN.md                         # This file - project context
├── .git/                           # Git repository
├── AI_Employee_Vault/              # ✅ Bronze Tier Implementation
│   ├── Dashboard.md                # Main dashboard
│   ├── Company_Handbook.md         # Rules of engagement
│   ├── Business_Goals.md           # Business objectives
│   ├── SETUP.md                    # Detailed setup guide
│   ├── README.md                   # This file's README
│   ├── Inbox/                      # Drop files here
│   ├── Needs_Action/               # Action files
│   ├── Done/                       # Completed items
│   ├── Plans/                      # AI-generated plans
│   ├── Logs/                       # System logs
│   └── scripts/                    # Python scripts
│       ├── watchers/               # Watcher modules
│       ├── orchestrator.py         # Main orchestrator
│       ├── verify.py               # Verification script
│       └── requirements.txt        # Dependencies
└── .qwen/
    └── skills/
        └── browsing-with-playwright/   # Playwright MCP browser automation skill
```

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Brain** | Qwen Code | Reasoning engine |
| **Memory** | Obsidian | Local Markdown dashboard |
| **Watchers** | Python 3.13+ | Sentinel scripts for monitoring |
| **MCP Servers** | Node.js 24+ | External system integration |
| **Browser Automation** | Playwright | Web interaction |
| **Version Control** | GitHub Desktop | Vault versioning |

## Development Conventions

### Folder Structure (Obsidian Vault)

```
Vault/
├── Inbox/              # Raw incoming items
├── Needs_Action/       # Items requiring processing
├── Plans/              # AI-generated plans
├── Pending_Approval/   # Awaiting human approval
├── Approved/           # Approved actions ready to execute
├── Rejected/           # Declined actions
├── Done/               # Completed items
├── Logs/               # Audit logs (YYYY-MM-DD.json)
├── Dashboard.md        # Real-time summary
├── Company_Handbook.md # Rules of engagement
└── Business_Goals.md   # Objectives and metrics
```

### Human-in-the-Loop Pattern

For sensitive actions, the AI writes an approval request file:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
created: 2026-03-26T10:30:00Z
status: pending
---

## Payment Details
- Amount: $500.00
- To: Client A

## To Approve
Move this file to /Approved folder.
```

### Security Best Practices

1. **Never store credentials in plain text** - Use environment variables or secrets manager
2. **Use .env files** (added to `.gitignore`) for local development
3. **Implement dry-run mode** for all action scripts
4. **Maintain audit logs** in `/Vault/Logs/`
5. **Rotate credentials monthly**

## Achievement Tiers

| Tier | Time | Deliverables | Status |
|------|------|--------------|--------|
| **Bronze** | 8-12 hrs | Obsidian vault, one Watcher, Qwen Code reading/writing | ✅ COMPLETE |
| **Silver** | 20-30 hrs | Multiple Watchers, Plan.md creation, one MCP server, HITL workflow | ⏳ Pending |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, multiple MCPs, Ralph Wiggum loop | ⏳ Pending |
| **Platinum** | 60+ hrs | Cloud deployment, Cloud/Local split, A2A upgrade, 24/7 operation | ⏳ Pending |

## Key Resources

- **Main Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Vault Setup**: `AI_Employee_Vault/SETUP.md`
- **Vault README**: `AI_Employee_Vault/README.md`
- **Qwen Code Docs**: https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows
- **MCP Introduction**: https://modelcontextprotocol.io/introduction
- **Agent Skills**: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- **Playwright**: https://playwright.dev/python/docs/intro

## Weekly Research Meetings

- **When**: Wednesdays at 10:00 PM
- **Zoom**: https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube**: https://www.youtube.com/@panaversity

## Troubleshooting

### Watcher Not Starting

**Error:** `ModuleNotFoundError: No module named 'watchdog'`

**Solution:**
```bash
cd AI_Employee_Vault/scripts
pip install -r requirements.txt
```

### Gmail Authentication Fails

See `AI_Employee_Vault/SETUP.md` for detailed Gmail API setup instructions.

### Files Not Being Processed

1. Ensure watcher is running
2. Check `scripts/watchers.log` for errors
3. Verify file is in `Inbox/` not `Needs_Action/`

---

*Bronze Tier v0.1 - Built with ❤️ for the Personal AI Employee Hackathon 0*  
*Powered by Qwen Code*
