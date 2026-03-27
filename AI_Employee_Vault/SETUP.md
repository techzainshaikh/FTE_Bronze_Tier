# AI Employee Bronze Tier - Setup Guide

## Quick Start

This guide will help you set up and run the Bronze Tier of your Personal AI Employee using Qwen Code.

### What is Bronze Tier?

Bronze Tier is the foundation level that includes:
- ✅ Obsidian vault with Dashboard.md and Company_Handbook.md
- ✅ One working Watcher script (File System Watcher)
- ✅ Qwen Code integration for processing
- ✅ Basic folder structure: /Inbox, /Needs_Action, /Done
- ✅ All AI functionality implemented as agent skills

---

## Prerequisites

Before starting, ensure you have:

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.13+ | Watcher scripts |
| Qwen Code | Latest | AI reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base/GUI |
| Git | Latest | Version control |

---

## Installation Steps

### Step 1: Install Python Dependencies

Open a terminal in the `scripts` directory:

```bash
cd F:\Hackathon_0\AI_Employee_Vault\scripts

# Using pip
pip install -r requirements.txt

# Or using uv (recommended)
uv pip install -r requirements.txt
```

### Step 2: Verify Installation

Run the verification script:

```bash
python -c "from watchdog.observers import Observer; print('✅ Watchdog installed')"
```

### Step 3: Open Vault in Obsidian

1. Open Obsidian
2. Click "Open folder as vault"
3. Select: `F:\Hackathon_0\AI_Employee_Vault`

You should see the folder structure:
```
AI_Employee_Vault/
├── Dashboard.md
├── Company_Handbook.md
├── Business_Goals.md
├── Inbox/          # Drop files here
├── Needs_Action/   # Files to process
├── Done/           # Completed items
├── Plans/          # Action plans
└── Logs/           # System logs
```

---

## Running the System

### Option 1: Run File System Watcher (Recommended for Bronze)

```bash
cd F:\Hackathon_0\AI_Employee_Vault\scripts

# Start the file watcher
python watchers/filesystem_watcher.py ..
```

This will:
- Monitor the `Inbox` folder for new files
- Create action files in `Needs_Action` when files are dropped
- Log all activity to `watchers.log`

### Option 2: Run the Orchestrator

```bash
cd F:\Hackathon_0\AI_Employee_Vault\scripts

# Start the orchestrator (manages watchers + processing)
python orchestrator.py ..
```

### Option 3: Process Files Manually with Qwen Code

Drop a file in `Inbox/`, then run:

```bash
qwen "Check the Needs_Action folder in AI_Employee_Vault and process all pending items according to the Company Handbook"
```

---

## Testing the System

### Test File System Watcher

1. **Start the watcher:**
   ```bash
   python watchers/filesystem_watcher.py ..
   ```

2. **Drop a test file:**
   - Create a text file: `F:\Hackathon_0\AI_Employee_Vault\Inbox\test_document.txt`
   - Add some content: "This is a test document for processing"

3. **Check the result:**
   - Watcher should create an action file in `Needs_Action/`
   - File will be named: `FILE_test_document.txt_YYYYMMDD_HHMMSS.md`

4. **Process with Qwen Code:**
   ```bash
   qwen "Read the file in Needs_Action folder and summarize what action is needed"
   ```

### Expected Output

After dropping a file, you should see:
```
📁 File System Watcher starting...
Drop folder: F:\Hackathon_0\AI_Employee_Vault\Inbox
Press Ctrl+C to stop

2026-03-26 10:00:00 - FileSystemWatcher - INFO - Starting FileSystemWatcher
2026-03-26 10:00:00 - FileSystemWatcher - INFO - Watching folder: F:\Hackathon_0\AI_Employee_Vault\Inbox
2026-03-26 10:00:05 - FileSystemWatcher - INFO - Processed file: test_document.txt
2026-03-26 10:00:05 - FileSystemWatcher - INFO - Created action file: FILE_test_document.txt_20260326_100005.md
```

---

## Gmail Watcher Setup (Optional)

For Gmail integration, you need to set up Google API credentials:

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable the **Gmail API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API" and enable it

### Step 2: Create OAuth Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. Select "Desktop app"
4. Download the `credentials.json` file

### Step 3: Place Credentials

```bash
# Create credentials folder
mkdir F:\Hackathon_0\AI_Employee_Vault\scripts\credentials

# Copy your downloaded credentials.json to:
F:\Hackathon_0\AI_Employee_Vault\scripts\credentials\gmail_credentials.json
```

### Step 4: First-Time Authentication

Run the Gmail watcher (this will open a browser for authentication):

```bash
cd F:\Hackathon_0\AI_Employee_Vault\scripts
python watchers/gmail_watcher.py ..
```

Follow the browser prompts to authenticate. A `token.json` file will be created for future use.

### Step 5: Run Gmail Watcher

```bash
python watchers/gmail_watcher.py ..
```

This will:
- Check Gmail every 120 seconds
- Create action files for unread emails
- Mark emails as processed internally

---

## Daily Workflow

### Morning (8:00 AM)

1. Open Obsidian vault
2. Check `Dashboard.md` for overnight activity
3. Review `Needs_Action/` folder

### During Day

1. Drop files in `Inbox/` for processing
2. Qwen Code processes action files
3. Review completed items in `Done/`

### Evening (6:00 PM)

1. Review day's activity in `Logs/`
2. Check `Dashboard.md` for summary
3. Plan next day's priorities

---

## Troubleshooting

### Watcher Not Starting

**Error:** `ModuleNotFoundError: No module named 'watchdog'`

**Solution:**
```bash
pip install -r requirements.txt
```

### Gmail Authentication Fails

**Error:** `Credentials file not found`

**Solution:**
1. Ensure `gmail_credentials.json` is in `scripts/credentials/`
2. Check file permissions
3. Re-download credentials from Google Cloud Console

### Files Not Being Processed

**Check:**
1. Is the watcher running?
2. Is the file in `Inbox/` or `Needs_Action/`?
3. Check `watchers.log` for errors

### Qwen Code Not Processing

**Try:**
```bash
qwen "Read the Company_Handbook.md and process all files in Needs_Action folder"
```

---

## Next Steps (Silver Tier)

Once Bronze Tier is working, consider upgrading to Silver:

- [ ] Add Gmail Watcher
- [ ] Implement MCP servers for email sending
- [ ] Add human-in-the-loop approval workflow
- [ ] Create automated scheduling with cron/Task Scheduler
- [ ] Add LinkedIn/Twitter posting capability

---

## Support & Resources

- **Main Blueprint**: `F:\Hackathon_0\Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Qwen Code Docs**: https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows
- **Weekly Meetings**: Wednesdays 10:00 PM on Zoom

---

*Bronze Tier v0.1 - Powered by Qwen Code*
