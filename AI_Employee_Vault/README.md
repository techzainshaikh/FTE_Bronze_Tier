# AI Employee Bronze Tier - README

## Overview

This is your Personal AI Employee - Bronze Tier implementation. It provides the foundation for an autonomous AI agent that monitors your files and emails, creating actionable tasks for Qwen Code to process.

## Quick Start

### 1. Install Dependencies

```bash
cd scripts
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
python verify.py
```

Expected output: All checks should pass ✅

### 3. Start the File System Watcher

```bash
python watchers/filesystem_watcher.py ..
```

### 4. Test It

1. Keep the watcher running
2. Drop a new file in the `Inbox/` folder
3. Watch as an action file is created in `Needs_Action/`

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md           # Main dashboard - open in Obsidian
├── Company_Handbook.md    # Rules and guidelines for AI
├── Business_Goals.md      # Your business objectives
├── SETUP.md               # Detailed setup instructions
├── Inbox/                 # Drop files here for processing
├── Needs_Action/          # Action files created by watchers
├── Done/                  # Completed items
├── Plans/                 # AI-generated action plans
├── Logs/                  # System logs
├── Pending_Approval/      # Items awaiting human approval
├── Approved/              # Approved actions
├── Rejected/              # Rejected actions
└── scripts/               # Python scripts
    ├── watchers/          # Watcher modules
    ├── orchestrator.py    # Main orchestrator
    ├── verify.py          # Verification script
    └── requirements.txt   # Python dependencies
```

## How It Works

### 1. File System Watcher

Monitors the `Inbox/` folder for new files:

```bash
python watchers/filesystem_watcher.py ..
```

When you drop a file in `Inbox/`:
- Watcher detects the new file
- Creates a markdown action file in `Needs_Action/`
- Includes file metadata and suggested actions

### 2. Gmail Watcher (Optional)

Monitors Gmail for new unread emails:

```bash
# First, set up Gmail credentials
# See SETUP.md for detailed instructions
python watchers/gmail_watcher.py ..
```

### 3. Processing with Qwen Code

Once action files are in `Needs_Action/`, use Qwen Code to process them:

```bash
qwen "Check the Needs_Action folder and process all pending items according to the Company Handbook"
```

### 4. Orchestrator (Optional)

Run the orchestrator to manage watchers and processing:

```bash
python orchestrator.py ..
```

## Daily Workflow

### Morning
1. Open `Dashboard.md` in Obsidian
2. Review overnight activity
3. Check `Needs_Action/` for pending items

### During Day
1. Drop files in `Inbox/` for processing
2. Watcher creates action files automatically
3. Process with Qwen Code

### Evening
1. Review completed items in `Done/`
2. Check logs in `Logs/`
3. Plan next day

## Commands Reference

### Start Watchers

```bash
# File System Watcher
python watchers/filesystem_watcher.py ..

# Gmail Watcher (requires setup)
python watchers/gmail_watcher.py ..

# Both via Orchestrator
python orchestrator.py ..
```

### Process Files

```bash
# Process Needs_Action once
python orchestrator.py --process ..

# Check system status
python orchestrator.py --status ..
```

### Verify System

```bash
# Run verification
python verify.py
```

## Configuration

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Key settings:
- `VAULT_PATH`: Path to your Obsidian vault
- `LOG_LEVEL`: Logging verbosity (INFO, DEBUG, WARNING)
- `DRY_RUN`: Set to `true` to prevent external actions

## Troubleshooting

### Watcher Not Starting

**Error:** `ModuleNotFoundError: No module named 'watchdog'`

**Solution:**
```bash
pip install -r requirements.txt
```

### Gmail Authentication Fails

See `SETUP.md` for detailed Gmail API setup instructions.

### Files Not Being Processed

1. Ensure watcher is running
2. Check `watchers.log` for errors
3. Verify file is in `Inbox/` not `Needs_Action/`

## Next Steps (Silver Tier)

After mastering Bronze Tier, consider upgrading:

- [ ] Add Gmail Watcher integration
- [ ] Implement MCP servers for sending emails
- [ ] Add human-in-the-loop approval workflow
- [ ] Set up automated scheduling
- [ ] Add social media posting capability

## Support

- **Setup Guide**: See `SETUP.md`
- **Company Rules**: See `Company_Handbook.md`
- **Business Goals**: See `Business_Goals.md`
- **Main Blueprint**: `F:\Hackathon_0\Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`

## Version

Bronze Tier v0.1 - Powered by Qwen Code

---

*Built with ❤️ for the Personal AI Employee Hackathon 0*
