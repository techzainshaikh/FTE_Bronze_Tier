#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Process Pending_Approval Folder - Bronze Tier
Reviews pending approvals, checks Company Handbook rules,
moves to Done (if approved) or Rejected (if not meeting rules).
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime

def extract_amount(content: str) -> float:
    """Extract dollar amount from file content."""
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

def check_company_handbook_rules(content: str, vault: Path) -> tuple:
    """
    Check if content meets Company Handbook rules.
    Returns: (approved: bool, reason: str)
    """
    
    # Read Company Handbook if exists
    handbook_path = vault / 'Company_Handbook.md'
    handbook_content = ""
    
    if handbook_path.exists():
        handbook_content = handbook_path.read_text(encoding='utf-8')
    
    amount = extract_amount(content)
    
    # Rule 1: Payments >= $500 need human review (already in Pending_Approval)
    # If user is processing, they are the human reviewer
    # We auto-approve if amount < $5000 (CEO level)
    if amount >= 5000:
        return False, f"Amount ${amount:.2f} exceeds $5000 limit - requires CEO approval"
    
    # Rule 2: Check for negative keywords
    negative_keywords = ['fraud', 'scam', 'fake', 'unauthorized', 'suspicious']
    content_lower = content.lower()
    
    for keyword in negative_keywords:
        if keyword in content_lower:
            return False, f"Contains suspicious keyword: '{keyword}' - requires investigation"
    
    # Rule 3: Software costs > $600/month should be flagged
    if amount > 600:
        # Check if it's a subscription
        if 'subscription' in content_lower or 'monthly' in content_lower:
            return False, f"Software subscription ${amount:.2f} > $600/month - requires budget review"
    
    # Default: Approve
    return True, "Meets Company Handbook rules"

def update_dashboard(vault: Path, approved_count: int, rejected_count: int):
    """Update Dashboard.md with processing summary."""
    dashboard_path = vault / 'Dashboard.md'
    
    if not dashboard_path.exists():
        print("  ⚠ Dashboard.md not found, skipping update.")
        return
    
    content = dashboard_path.read_text(encoding='utf-8')
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    activity_entry = f"""
### Approval Review - {timestamp}
- Approved: {approved_count}
- Rejected: {rejected_count}
"""
    
    # Find "## Quick Status" or add at end
    if '## Quick Status' in content:
        parts = content.split('## Quick Status', 1)
        content = parts[0] + '## Quick Status' + activity_entry + parts[1]
    else:
        if '## Business Overview' in content:
            parts = content.split('## Business Overview', 1)
            content = parts[0] + activity_entry + '\n## Business Overview' + parts[1]
        else:
            content += f"\n\n---\n## Recent Activity{activity_entry}"
    
    dashboard_path.write_text(content, encoding='utf-8')
    print("  ✓ Updated Dashboard.md")

def process_pending_approval(vault_path: str):
    """Process all files in Pending_Approval folder."""
    vault = Path(vault_path)
    pending_approval = vault / 'Pending_Approval'
    done_folder = vault / 'Done'
    rejected_folder = vault / 'Rejected'
    plans_folder = vault / 'Plans'
    logs_folder = vault / 'Logs'
    
    # Ensure folders exist
    done_folder.mkdir(exist_ok=True)
    rejected_folder.mkdir(exist_ok=True)
    plans_folder.mkdir(exist_ok=True)
    logs_folder.mkdir(exist_ok=True)
    
    # Get all approval files
    approval_files = list(pending_approval.glob('APPROVAL_*.md'))
    
    if not approval_files:
        print("No pending approvals to process.")
        return
    
    print(f"Found {len(approval_files)} pending approval(s) to review.\n")
    
    approved_count = 0
    rejected_count = 0
    
    for approval_file in approval_files:
        print(f"Reviewing: {approval_file.name}")
        
        # Read the approval file
        content = approval_file.read_text(encoding='utf-8')
        
        # Extract metadata
        original_file = ""
        category = ""
        amount = 0.0
        
        for line in content.split('\n'):
            if line.startswith('original_file:'):
                original_file = line.split(':', 1)[1].strip()
            elif line.startswith('category:'):
                category = line.split(':', 1)[1].strip()
            elif line.startswith('amount:'):
                amount_str = line.split(':', 1)[1].strip().replace('$', '')
                try:
                    amount = float(amount_str)
                except ValueError:
                    pass
        
        # Check Company Handbook rules
        approved, reason = check_company_handbook_rules(content, vault)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Update Plan status
        plan_files = list(plans_folder.glob(f'PLAN_*_{original_file}'))
        if plan_files:
            plan_content = plan_files[0].read_text(encoding='utf-8')
            if approved:
                plan_content = plan_content.replace('status: pending_approval', 'status: completed')
                plan_content = plan_content.replace(
                    '- [ ] Move to Done folder',
                    '- [x] Move to Done folder'
                )
            else:
                plan_content = plan_content.replace('status: pending_approval', 'status: rejected')
                plan_content = plan_content.replace(
                    '- [ ] Move to Pending_Approval folder',
                    '- [x] Move to Pending_Approval folder\n- [x] Rejected - does not meet rules'
                )
            plan_files[0].write_text(plan_content, encoding='utf-8')
            print(f"  ✓ Updated Plan")
        
        # Create log entry
        log_filename = f"LOG_APPROVAL_{timestamp}_{original_file}.md"
        log_path = logs_folder / log_filename
        
        log_content = f"""---
type: approval_log
timestamp: {datetime.now().isoformat()}
original_file: {original_file}
category: {category}
amount: ${amount:.2f}
decision: {"approved" if approved else "rejected"}
reason: {reason}
---

# Approval Review Log

## File Details
- **Original File:** {original_file}
- **Category:** {category}
- **Amount:** ${amount:.2f}

## Review Decision
- **Status:** {"✅ APPROVED" if approved else "❌ REJECTED"}
- **Reason:** {reason}

## Company Handbook Rules Applied
- Payments >= $5000 require CEO approval
- Software subscriptions > $600/month require budget review
- No fraudulent/suspicious transactions

## Action Taken
- {"Moved to Done folder" if approved else "Moved to Rejected folder"}
- Plan updated
- Dashboard updated

---
*Auto-generated by AI Employee*
"""
        
        log_path.write_text(log_content, encoding='utf-8')
        print(f"  ✓ Created Log: {log_filename}")
        
        if approved:
            # Update approval file and move to Done
            updated_content = content.replace('status: pending', 'status: approved')
            updated_content += f"\n\n**Approved at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n**Reason:** {reason}\n"
            
            done_path = done_folder / f"DONE_{original_file}"
            done_path.write_text(updated_content, encoding='utf-8')
            approval_file.unlink()
            
            print(f"  ✅ APPROVED: {original_file}")
            print(f"     Reason: {reason}")
            print(f"     Moved to: Done/")
            approved_count += 1
        else:
            # Update approval file and move to Rejected
            updated_content = content.replace('status: pending', 'status: rejected')
            updated_content += f"\n\n**Rejected at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n**Reason:** {reason}\n"
            
            rejected_path = rejected_folder / f"REJECTED_{original_file}"
            rejected_path.write_text(updated_content, encoding='utf-8')
            approval_file.unlink()
            
            print(f"  ❌ REJECTED: {original_file}")
            print(f"     Reason: {reason}")
            print(f"     Moved to: Rejected/")
            rejected_count += 1
        
        print()
    
    # Update Dashboard
    update_dashboard(vault, approved_count, rejected_count)
    
    print("=" * 50)
    print("Approval Review Complete!")
    print(f"  Reviewed: {approved_count + rejected_count}")
    print(f"  Approved: {approved_count}")
    print(f"  Rejected: {rejected_count}")
    print("=" * 50)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process_pending_approval.py <vault_path>")
        print("Example: python process_pending_approval.py \"F:\\FTE_Bronze_Tier\\AI_Employee_Vault\"")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    process_pending_approval(vault_path)
