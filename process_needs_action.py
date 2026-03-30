#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Needs_Action Folder - Bronze Tier
Automatically processes files, creates plans, moves to Done or Pending_Approval.
Also updates Dashboard.md
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime

def extract_amount(content: str) -> float:
    """Extract dollar amount from file content."""
    # Look for patterns like $100, $1,000, Amount: 500, etc.
    patterns = [
        r'\$([\d,]+\.?\d*)',
        r'Amount[:\s]*\$?([\d,]+\.?\d*)',
        r'(\d+)\s*dollars',
    ]
    for pattern in patterns:
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
    return 0.0

def needs_approval(content: str) -> bool:
    """Check if file needs human approval based on Company Handbook rules."""
    amount = extract_amount(content)
    
    # SMART ROUTING:
    # - Amount < $500: Auto-approve (Done)
    # - Amount >= $500: Human approval required (Pending_Approval)
    if amount >= 500:
        return True
    
    # Check for approval keywords (regardless of amount)
    approval_keywords = ['approval required', 'needs review', 'sensitive', 
                         'new client', 'cancel subscription', 'legal', 
                         'fraud', 'unauthorized']
    content_lower = content.lower()
    for keyword in approval_keywords:
        if keyword in content_lower:
            return True
    
    # Default: Auto-approve routine tasks
    return False

def update_dashboard(vault: Path, processed_count: int, approved_count: int, pending_count: int):
    """Update Dashboard.md with processing summary."""
    dashboard_path = vault / 'Dashboard.md'
    
    if not dashboard_path.exists():
        print("  ⚠ Dashboard.md not found, skipping update.")
        return
    
    content = dashboard_path.read_text(encoding='utf-8')
    
    # Add activity entry
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    activity_entry = f"""
### Activity - {timestamp}
- Files processed: {processed_count}
- Auto-approved: {approved_count}
- Pending approval: {pending_count}
"""
    
    # Find "## Quick Status" or add at end
    if '## Quick Status' in content:
        # Add after Quick Status section
        parts = content.split('## Quick Status', 1)
        content = parts[0] + '## Quick Status' + activity_entry + parts[1]
    else:
        # Add before "## Business Overview" or at end
        if '## Business Overview' in content:
            parts = content.split('## Business Overview', 1)
            content = parts[0] + activity_entry + '\n## Business Overview' + parts[1]
        else:
            content += f"\n\n---\n## Recent Activity{activity_entry}"
    
    dashboard_path.write_text(content, encoding='utf-8')
    print("  ✓ Updated Dashboard.md")

def process_needs_action(vault_path: str):
    vault = Path(vault_path)
    needs_action = vault / 'Needs_Action'
    done_folder = vault / 'Done'
    plans_folder = vault / 'Plans'
    logs_folder = vault / 'Logs'
    pending_approval = vault / 'Pending_Approval'
    
    # Ensure folders exist
    done_folder.mkdir(exist_ok=True)
    plans_folder.mkdir(exist_ok=True)
    logs_folder.mkdir(exist_ok=True)
    pending_approval.mkdir(exist_ok=True)
    
    # Get all action files
    action_files = list(needs_action.glob('FILE_*.md'))
    
    if not action_files:
        print("No files to process in Needs_Action folder.")
        return
    
    print(f"Found {len(action_files)} file(s) to process.\n")
    
    processed_count = 0
    approved_count = 0
    pending_count = 0
    
    for action_file in action_files:
        print(f"Processing: {action_file.name}")
        
        # Read the action file
        content = action_file.read_text(encoding='utf-8')
        
        # Extract metadata from frontmatter
        original_name = ""
        category = "unknown"
        file_hash = ""
        
        for line in content.split('\n'):
            if line.startswith('original_name:'):
                original_name = line.split(':', 1)[1].strip()
            elif line.startswith('category:'):
                category = line.split(':', 1)[1].strip()
            elif line.startswith('file_hash:'):
                file_hash = line.split(':', 1)[1].strip()
        
        # Check if needs approval
        requires_approval = needs_approval(content)
        amount = extract_amount(content)
        
        # Create Plan file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_filename = f"PLAN_{timestamp}_{original_name}.md"
        plan_path = plans_folder / plan_filename
        
        if requires_approval:
            status = "pending_approval"
            decision = f"Requires human approval (Amount: ${amount:.2f} >= $500)"
            destination = "Pending_Approval"
            pending_count += 1
        else:
            status = "completed"
            decision = "Auto-approved (routine task)"
            destination = "Done"
            approved_count += 1
        
        plan_content = f"""---
type: plan
created: {datetime.now().isoformat()}
status: {status}
priority: {"high" if requires_approval else "normal"}
original_file: {original_name}
category: {category}
amount: ${amount:.2f}
---

# Plan: Process {original_name}

## Objective
Process the file according to Company Handbook rules.

## Steps
- [x] Read action file
- [x] Categorize as: {category}
- [x] Apply Company Handbook rules
- [x] Check approval requirements
- [{"x" if not requires_approval else " "}] Move to Done folder
- [{"x" if requires_approval else " "}] Move to Pending_Approval folder

## Processing Summary
- **Original File:** {original_name}
- **Category:** {category}
- **Amount:** ${amount:.2f}
- **Processed At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Decision:** {decision}

## Approval Rules (Company Handbook)
- Payments >= $500 require human approval
- New client emails require approval
- Subscription cancellations require approval

## Notes
{decision}

---
*Auto-generated by process_needs_action.py*
"""
        
        # Write plan file
        plan_path.write_text(plan_content, encoding='utf-8')
        print(f"  ✓ Created Plan: {plan_filename}")
        
        # Create log entry
        log_filename = f"LOG_{timestamp}.md"
        log_path = logs_folder / log_filename
        
        log_content = f"""---
type: log_entry
timestamp: {datetime.now().isoformat()}
action: {"pending_approval" if requires_approval else "processed"}
original_file: {original_name}
category: {category}
amount: ${amount:.2f}
---

# Processing Log

## Action Taken
- Read action file: {action_file.name}
- Created plan: {plan_filename}
- {"Moved to Pending_Approval (requires human review)" if requires_approval else "Moved to Done folder"}

## Details
- **Category:** {category}
- **Amount:** ${amount:.2f}
- **Requires Approval:** {"Yes" if requires_approval else "No"}
- **File Hash:** {file_hash}
- **Processing Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Status
{"⏳ Pending human approval" if requires_approval else "✅ Completed successfully"}

---
*Auto-generated by AI Employee*
"""
        
        log_path.write_text(log_content, encoding='utf-8')
        print(f"  ✓ Created Log: {log_filename}")
        
        # Update action file with completion status
        updated_content = content.replace('status: pending', f'status: {status}')
        updated_content = updated_content.replace(
            '## Notes\n[Add any notes or actions taken here]',
            f'## Notes\nProcessed at {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\nPlan created: {plan_filename}\nDecision: {decision}'
        )
        
        # Move to appropriate folder
        if requires_approval:
            # Create approval request
            approval_content = f"""---
type: approval_request
original_file: {original_name}
category: {category}
amount: ${amount:.2f}
created: {datetime.now().isoformat()}
status: pending
---

# Approval Required

## File Details
- **Original File:** {original_name}
- **Category:** {category}
- **Amount:** ${amount:.2f}

## Why Approval is Required
According to Company Handbook rules:
- Payments >= $500 require human approval
- This file contains: ${amount:.2f}

## Action File Content
{updated_content}

---

## To Approve
Move this file to **Done** folder.

## To Reject
Move this file to **Rejected** folder or add comments above.

*Auto-generated by AI Employee*
"""
            approval_path = pending_approval / f"APPROVAL_{original_name}.md"
            approval_path.write_text(approval_content, encoding='utf-8')
            print(f"  ⏳ Moved to Pending_Approval: APPROVAL_{original_name}.md")
        else:
            # Move to Done
            done_path = done_folder / action_file.name
            done_path.write_text(updated_content, encoding='utf-8')
            action_file.unlink()  # Delete original
            print(f"  ✓ Moved to Done: {action_file.name}")
        
        processed_count += 1
        print()
    
    # Update Dashboard
    update_dashboard(vault, processed_count, approved_count, pending_count)
    
    print("=" * 50)
    print("Processing Complete!")
    print(f"  Files processed: {processed_count}")
    print(f"  Auto-approved (Done): {approved_count}")
    print(f"  Pending approval: {pending_count}")
    print("=" * 50)
    
    if pending_count > 0:
        print("\n⚠️  ACTION REQUIRED:")
        print(f"   Check Pending_Approval folder for {pending_count} file(s) awaiting review.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process_needs_action.py <vault_path>")
        print("Example: python process_needs_action.py \"F:\\FTE_Bronze_Tier\\AI_Employee_Vault\"")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    process_needs_action(vault_path)
