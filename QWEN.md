# FTE_Bronze_Tier - Personal AI Employee Project

## Project Overview

This is a **Bronze Tier** implementation of a "Digital FTE" (Full-Time Equivalent) - an autonomous AI employee system. The project is part of the "Personal AI Employee Hackathon" initiative, which aims to build local-first, agent-driven automation systems that manage personal and business affairs 24/7.

**Status: Bronze Tier Complete ✅**

### Purpose

The system uses **Qwen Code (Brain)** as the reasoning engine and **Obsidian** (Markdown-based) as the knowledge dashboard, with lightweight Python "Watcher" scripts monitoring external inputs (Gmail, WhatsApp, filesystems) to trigger AI actions.

### Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Watchers      │────▶│   Claude Code    │────▶│   MCP Servers   │
│ (Python Scripts)│     │  (Reasoning)     │     │  (Actions)      │
│ - Gmail         │     │  - Reads Vault   │     │ - Browser       │
│ - WhatsApp      │     │  - Creates Plans │     │ - Email         │
│ - Filesystem    │     │  - Human-in-loop │     │ - Filesystem    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │   Obsidian Vault │
                        │  (Memory/GUI)    │
                        │ - Dashboard.md   │
                        │ - Needs_Action/  │
                        │ - Done/          │
                        └──────────────────┘
```

### Key Components

| Component | Description |
|-----------|-------------|
| **Obsidian Vault** | Local Markdown knowledge base serving as long-term memory and GUI |
| **Claude Code** | Primary AI reasoning engine with Ralph Wiggum persistence loop |
| **Watcher Scripts** | Python scripts monitoring Gmail, WhatsApp, filesystems for triggers |
| **MCP Servers** | Model Context Protocol servers for external actions (browser, email, etc.) |
| **Human-in-the-Loop** | Approval workflow for sensitive actions via file movement |

## Installed Skills

### browsing-with-playwright

Browser automation skill using Playwright MCP server for web interactions.

**Location:** `.qwen/skills/browsing-with-playwright/`

**Capabilities:**
- Navigate websites, fill forms, click elements
- Take screenshots and extract data
- Execute JavaScript on pages
- Handle dialogs, dropdowns, and file uploads

**Server Management:**
```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop the server
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify server is running
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

**Usage Example:**
```bash
# Call a tool via the MCP client
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://example.com"}'
```

### process-inbox

File inbox processing skill for handling dropped files and creating action items.

**Location:** `.qwen/skills/process-inbox/`

**Capabilities:**
- Process files from `Needs_Action/` folder
- Categorize tasks based on file type
- Apply Company Handbook rules for decision-making
- Move completed items to `Done/` folder
- Create approval requests for sensitive actions

**Usage Example:**
```bash
# Process all pending items
claude "Process all files in AI_Employee_Vault/Needs_Action folder according to Company_Handbook rules"
```

## Directory Structure

```
FTE_Bronze_Tier/
├── AI_Employee_Vault/           # Obsidian vault
│   ├── Dashboard.md             # Main dashboard
│   ├── Company_Handbook.md      # Rules and guidelines
│   ├── Inbox/                   # Drop folder for watcher
│   ├── Needs_Action/            # Pending action items
│   ├── Pending_Approval/        # Awaiting human approval
│   ├── Plans/                   # Multi-step task plans
│   └── Done/                    # Completed items
├── .qwen/
│   └── skills/
│       ├── browsing-with-playwright/
│       │   ├── SKILL.md
│       │   ├── references/
│       │   │   └── playwright-tools.md
│       │   └── scripts/
│       │       ├── mcp-client.py
│       │       ├── start-server.sh
│       │       ├── stop-server.sh
│       │       └── verify.py
│       └── process-inbox/
│           └── SKILL.md
├── filesystem_watcher.py        # File monitoring script
├── requirements.txt             # Python dependencies
├── skills-lock.json             # Skill version tracking
├── QWEN.md                      # This file
└── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md
```

## Building and Running

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| Claude Code | Latest | AI reasoning engine |
| Python | 3.13+ | Watcher scripts |
| Node.js | v24+ LTS | MCP servers |
| Obsidian | v1.10.6+ | Knowledge vault (optional) |

### Setup Steps

1. **Verify Claude Code installation:**
   ```bash
   claude --version
   ```

2. **Start Playwright MCP server (when browser automation needed):**
   ```bash
   bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh
   ```

3. **Create Obsidian vault structure:**
   ```
   YourVault/
   ├── Dashboard.md
   ├── Company_Handbook.md
   ├── Inbox/
   ├── Needs_Action/
   ├── In_Progress/
   ├── Pending_Approval/
   └── Done/
   ```

### Key Commands

```bash
# List available Playwright MCP tools
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py list \
  -u http://localhost:8808

# Emit tool documentation
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py emit \
  -u http://localhost:8808

# Verify server health
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

## Development Conventions

### File Naming

- **Watcher scripts:** `*_watcher.py` (e.g., `gmail_watcher.py`, `whatsapp_watcher.py`)
- **Action files:** Prefix with type (`EMAIL_*.md`, `FILE_*.md`, `TASK_*.md`)
- **Approval requests:** `APPROVAL_*.md` in `Pending_Approval/`

### Markdown Schema Patterns

**Action File Template:**
```markdown
---
type: email
from: sender@example.com
subject: Subject Line
received: 2026-01-07T10:30:00Z
priority: high
status: pending
---

## Email Content
[Content here]

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
```

**Approval Request Template:**
```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client Name
created: 2026-01-07T10:30:00Z
status: pending
---

## Details
[Details here]

## To Approve
Move this file to /Approved folder.
```

### Human-in-the-Loop Pattern

For sensitive actions (payments, sending emails, posting to social media):

1. Claude creates approval request in `Pending_Approval/`
2. User reviews and moves file to `Approved/` or `Rejected/`
3. Orchestrator detects approved files and executes MCP actions

### Ralph Wiggum Persistence Loop

Use the Ralph Wiggum pattern to keep Claude working on multi-step tasks:

```bash
# Start a Ralph loop
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Testing Practices

1. **Verify MCP server** before browser automation tasks
2. **Test watcher scripts** individually before integration
3. **Use sandbox mode** for payment/banking integrations
4. **Log all actions** to `Dashboard.md` for audit trail

## Tier Progression

This project is at **Bronze Tier** (Foundation):

- [x] Obsidian vault structure
- [x] Playwright MCP integration
- [ ] Watcher script implementation (Gmail/WhatsApp/Filesystem)
- [ ] Claude Code reading/writing to vault
- [ ] Basic folder workflow (`/Inbox` → `/Needs_Action` → `/Done`)

### Next Steps (Silver Tier)

1. Implement 2+ Watcher scripts
2. Create MCP server for email sending
3. Implement human-in-the-loop approval workflow
4. Add scheduled tasks via cron/Task Scheduler

## References

- [Full Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Playwright Tools Reference](./.qwen/skills/browsing-with-playwright/references/playwright-tools.md)
- [Ralph Wiggum Pattern](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
