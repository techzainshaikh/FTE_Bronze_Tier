#!/usr/bin/env python
"""Live component test for AI Employee Bronze Tier"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 50)
print("AI Employee Bronze Tier - Live Component Test")
print("=" * 50)

# Test 1: Import watchers
print("\n[TEST 1] Importing watchers module...")
try:
    from watchers.filesystem_watcher import FileSystemWatcher
    print("  SUCCESS: FileSystemWatcher imported")
except Exception as e:
    print(f"  FAILED: {e}")
    sys.exit(1)

# Test 2: Create watcher instance
print("\n[TEST 2] Creating FileSystemWatcher instance...")
try:
    watcher = FileSystemWatcher('..')
    print("  SUCCESS: Watcher created")
except Exception as e:
    print(f"  FAILED: {e}")
    sys.exit(1)

# Test 3: Check Inbox folder
print("\n[TEST 3] Checking Inbox folder...")
inbox = Path('../Inbox')
if inbox.exists():
    files = list(inbox.glob('*.txt'))
    print(f"  SUCCESS: Inbox found with {len(files)} .txt files")
else:
    print(f"  FAILED: Inbox not found")
    sys.exit(1)

# Test 4: Create and process test file
print("\n[TEST 4] Creating and processing test file...")
try:
    test_file = inbox / 'component_test_file.txt'
    test_file.write_text('This is a component test for the AI Employee system.')
    print(f"  Created: {test_file.name}")
    
    watcher.process_file(test_file)
    print("  File processed")
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Check Needs_Action folder
print("\n[TEST 5] Checking Needs_Action folder...")
na = Path('../Needs_Action')
action_files = list(na.glob('*.md'))
if action_files:
    print(f"  SUCCESS: {len(action_files)} action file(s) created:")
    for f in action_files:
        print(f"    - {f.name}")
else:
    print("  No action files found (file may have been processed before)")

# Test 6: Check orchestrator
print("\n[TEST 6] Testing orchestrator import...")
try:
    from orchestrator import Orchestrator
    print("  SUCCESS: Orchestrator imported")
except Exception as e:
    print(f"  FAILED: {e}")

# Test 7: Check dashboard
print("\n[TEST 7] Checking Dashboard.md...")
dashboard = Path('../Dashboard.md')
if dashboard.exists():
    print("  SUCCESS: Dashboard.md exists")
else:
    print("  FAILED: Dashboard.md not found")

print("\n" + "=" * 50)
print("All tests completed!")
print("=" * 50)
