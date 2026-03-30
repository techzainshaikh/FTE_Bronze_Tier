---
name: process-inbox
description: |
  Process files in the AI Employee vault inbox. Reads files from Needs_Action folder,
  analyzes content, categorizes tasks, and moves completed items to Done folder.
  Use when new files are dropped into the vault for processing.
---

# Process Inbox Skill

This skill enables Claude Code to process files in the AI Employee vault, following the Bronze Tier requirements.

## Vault Structure

```
AI_Employee_Vault/
├── Dashboard.md
├── Company_Handbook.md
├── Inbox/
├── Needs_Action/
├── Pending_Approval/
├── Plans/
└── Done/
```

## Usage

### Process All Files in Needs_Action

```bash
claude "Process all files in AI_Employee_Vault/Needs_Action folder. Read each file, understand the task, take appropriate action based on Company_Handbook.md rules, and move completed items to Done folder."
```

### Process Specific File Type

```bash
claude "Process all FILE_*.md files in Needs_Action. Review the original file path, categorize the content, and update Dashboard.md with a summary."
```

### Review and Categorize

```bash
claude "Review all pending items in Needs_Action folder and create a summary report in Dashboard.md with prioritized action items."
```

## Workflow

1. **Read** Company_Handbook.md for rules of engagement
2. **List** files in Needs_Action folder
3. **Read** each action file to understand the task
4. **Categorize** based on file type and content
5. **Take Action** based on rules:
   - Auto-process routine tasks
   - Flag items >= $500 for approval
   - Create Plan.md for complex multi-step tasks
6. **Move** completed items to Done folder
7. **Update** Dashboard.md with summary

## File Templates

### Action File Format (Input)

```markdown
---
type: file_drop
original_name: document.pdf
category: document
size_kb: 256.50
source_path: C:/Users/Downloads/document.pdf
received: 2026-03-30T10:30:00
status: pending
---

# File Received for Processing

## File Details
- **Original Name:** document.pdf
- **Category:** document
- **Size:** 256.50 KB

## Suggested Actions
- [ ] Review file content
- [ ] Categorize appropriately
- [ ] Take necessary action
```

### Plan File Format (Output for complex tasks)

```markdown
---
type: plan
created: 2026-03-30T10:30:00
status: in_progress
priority: high
---

# Plan: [Task Name]

## Objective
[What needs to be accomplished]

## Steps
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

## Resources Needed
- [List any resources or approvals needed]

## Completion Criteria
[Define when this task is complete]
```

### Done File Format (Output)

```markdown
---
type: completed
original_type: file_drop
completed: 2026-03-30T11:45:00
processing_time_minutes: 15
---

# Completed: [Original File Name]

## Actions Taken
1. [Action 1]
2. [Action 2]

## Summary
[Brief summary of what was done]

## Follow-up Required
[Yes/No - Details if applicable]

---
*Processed by AI Employee*
```

## Decision Rules

### Auto-Process (No Approval Needed)
- ✅ Filing documents
- ✅ Categorizing transactions < $100
- ✅ Responding to routine inquiries with templates
- ✅ Data entry and organization

### Require Approval
- ⚠️ Payments >= $500
- ⚠️ Sending emails to new contacts
- ⚠️ Posting to social media
- ⚠️ Canceling subscriptions

### Escalate Immediately
- 🚨 Legal/compliance issues
- 🚨 Large unexpected transactions (>$5000)
- 🚨 Security concerns

## Integration with Watcher

The File System Watcher (`filesystem_watcher.py`) automatically creates action files in `Needs_Action/` when new files are dropped. This skill processes those action files.

### Start Watcher

```bash
# Start the file system watcher in background
python filesystem_watcher.py "F:\FTE_Bronze_Tier\AI_Employee_Vault"
```

### Trigger Processing

After watcher creates action files, trigger Claude:

```bash
claude "Check Needs_Action folder for new items and process them according to Company_Handbook rules"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No files in Needs_Action | Check if watcher is running and drop folder has files |
| File already processed | Check `.processed_files.log` for hash |
| Permission denied | Ensure Claude has write access to vault |
| Category unknown | Default to 'other' and flag for manual review |
