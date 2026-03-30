# AI Employee - Quick Start Guide

## Run with Qwen Code (Brain)

### Option 1: Using Start Script (Easiest)

```bash
# Windows
start.bat

# Or manually
python filesystem_watcher.py r"F:\FTE_Bronze_Tier\AI_Employee_Vault" r"F:\FTE_Bronze_Tier\AI_Employee_Vault\Inbox"
```

### Option 2: Step by Step

**Step 1: Install Dependencies**
```bash
cd F:\FTE_Bronze_Tier
pip install -r requirements.txt
```

**Step 2: Start Watcher**
```bash
python filesystem_watcher.py r"F:\FTE_Bronze_Tier\AI_Employee_Vault" r"F:\FTE_Bronze_Tier\AI_Employee_Vault\Inbox"
```

**Step 3: Drop a File**
- Copy any file to: `F:\FTE_Bronze_Tier\AI_Employee_Vault\Inbox\`

**Step 4: Process with Qwen Code**
- Open Qwen Code
- Prompt: `"Process all files in AI_Employee_Vault/Needs_Action folder"`

---

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md          # Main dashboard
├── Company_Handbook.md   # Rules and guidelines
├── Inbox/                # Drop files here
├── Needs_Action/         # Auto-created action items
├── Done/                 # Completed tasks
├── Pending_Approval/     # Awaiting approval
├── Plans/                # Multi-step plans
└── Logs/                 # Activity logs
```

---

## Usage Examples

### Process Files
```
"Read Company_Handbook.md and process all pending items in Needs_Action folder"
```

### Check Status
```
"Review Dashboard.md and update with current status from Needs_Action and Done folders"
```

### Create Plan
```
"Create a Plan.md for processing complex items in Needs_Action"
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Watcher not starting | Run `pip install -r requirements.txt` |
| No action files created | Check if file was dropped in Inbox folder |
| Qwen Code errors | Ensure vault path is correct |
