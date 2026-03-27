"""
Verification Script for AI Employee Bronze Tier

Run this script to verify all components are properly installed and configured.

Usage:
    python verify.py
"""

import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    print(f"\n{'='*50}")
    print("🐍 Python Version Check")
    print(f"{'='*50}")
    
    if version.major >= 3 and version.minor >= 10:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python 3.10+ required, found {version.major}.{version.minor}")
        return False


def check_dependencies():
    """Check if required dependencies are installed."""
    print(f"\n{'='*50}")
    print("📦 Dependencies Check")
    print(f"{'='*50}")
    
    dependencies = {
        'watchdog': 'File system monitoring',
        'google.oauth2': 'Gmail authentication (optional)',
        'googleapiclient': 'Gmail API access (optional)',
    }
    
    all_installed = True
    
    for package, purpose in dependencies.items():
        try:
            __import__(package)
            print(f"✅ {package}: {purpose}")
        except ImportError:
            if 'google' in package:
                print(f"⚠️  {package}: {purpose} (OPTIONAL - for Gmail watcher)")
            else:
                print(f"❌ {package}: {purpose}")
                all_installed = False
    
    return all_installed


def check_vault_structure():
    """Check if vault structure exists."""
    print(f"\n{'='*50}")
    print("📁 Vault Structure Check")
    print(f"{'='*50}")
    
    vault_path = Path(__file__).parent.parent  # Go up from scripts/ to vault/
    
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Done',
        'Plans',
        'Logs',
        'Pending_Approval',
    ]
    
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md',
    ]
    
    all_exist = True
    
    # Check folders
    for folder in required_folders:
        folder_path = vault_path / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f"✅ 📂 {folder}/")
        else:
            print(f"❌ 📂 {folder}/ (missing)")
            all_exist = False
    
    # Check files
    for file in required_files:
        file_path = vault_path / file
        if file_path.exists():
            print(f"✅ 📄 {file}")
        else:
            print(f"❌ 📄 {file} (missing)")
            all_exist = False
    
    return all_exist


def check_scripts():
    """Check if watcher scripts exist."""
    print(f"\n{'='*50}")
    print("🔧 Scripts Check")
    print(f"{'='*50}")
    
    scripts_path = Path(__file__).parent  # Current directory is scripts/
    
    if not scripts_path.exists():
        print(f"❌ Scripts directory not found")
        return False
    
    print(f"✅ Scripts directory exists")
    
    required_scripts = [
        'watchers/base_watcher.py',
        'watchers/filesystem_watcher.py',
        'watchers/gmail_watcher.py',
        'orchestrator.py',
        'requirements.txt',
    ]
    
    all_exist = True
    
    for script in required_scripts:
        script_path = scripts_path / script
        if script_path.exists():
            print(f"✅ {script}")
        else:
            print(f"❌ {script} (missing)")
            all_exist = False
    
    return all_exist


def check_watcher_imports():
    """Check if watcher modules can be imported."""
    print(f"\n{'='*50}")
    print("🔍 Import Check")
    print(f"{'='*50}")
    
    scripts_path = Path(__file__).parent  # Current directory is scripts/
    
    # Add scripts to path
    sys.path.insert(0, str(scripts_path))
    
    all_ok = True
    
    try:
        # Test base_watcher as part of watchers package
        from watchers import base_watcher
        print("✅ watchers.base_watcher imports correctly")
        
        # Test that classes are accessible
        _ = base_watcher.BaseWatcher
        _ = base_watcher.create_markdown_content
        print("✅ base_watcher classes accessible")
        
    except ImportError as e:
        print(f"❌ base_watcher import error: {e}")
        all_ok = False
    
    try:
        # Import filesystem_watcher (needed for relative imports)
        from watchers import filesystem_watcher
        print("✅ watchers.filesystem_watcher imports correctly")
        
        # Verify class is available
        _ = filesystem_watcher.FileSystemWatcher
        print("✅ FileSystemWatcher class accessible")
        
    except ImportError as e:
        print(f"❌ filesystem_watcher import error: {e}")
        all_ok = False
    
    try:
        # Import gmail_watcher (optional)
        from watchers import gmail_watcher
        print("✅ watchers.gmail_watcher imports correctly")
        
        # Verify class is available
        _ = gmail_watcher.GmailWatcher
        print("✅ GmailWatcher class accessible")
        
    except ImportError as e:
        print(f"⚠️  gmail_watcher import (optional): {e}")
        # Don't fail for gmail - it's optional
    
    return all_ok


def run_test():
    """Run a simple file drop test."""
    print(f"\n{'='*50}")
    print("🧪 File Drop Test")
    print(f"{'='*50}")
    
    vault_path = Path(__file__).parent.parent  # Go up from scripts/ to vault/
    inbox_path = vault_path / 'Inbox'
    
    # Create test file
    import time
    test_file = inbox_path / f"test_{int(time.time())}.txt"
    test_content = "AI Employee Bronze Tier - Test File\n\nThis is a test to verify the file system watcher is working correctly."
    
    try:
        test_file.write_text(test_content, encoding='utf-8')
        print(f"✅ Test file created: {test_file.name}")
        print(f"   Location: {inbox_path}")
        print(f"\n📝 Next steps:")
        print(f"   1. Run: python scripts/watchers/filesystem_watcher.py .")
        print(f"   2. Watch for action file creation in Needs_Action/")
        print(f"   3. Check watchers.log for activity")
        return True
        
    except Exception as e:
        print(f"❌ Error creating test file: {e}")
        return False


def print_summary(results: dict):
    """Print summary of verification results."""
    print(f"\n{'='*50}")
    print("📊 Verification Summary")
    print(f"{'='*50}")
    
    checks = [
        ("Python Version", results['python']),
        ("Dependencies", results['dependencies']),
        ("Vault Structure", results['vault']),
        ("Scripts", results['scripts']),
        ("Imports", results['imports']),
    ]
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    for name, result in checks:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    # Test is informational, not required for bronze tier
    if 'test' in results:
        status = "✅ PASS" if results['test'] else "⚠️  SKIPPED"
        print(f"{status} - File Drop Test")
    
    print(f"\n{'='*50}")
    print(f"Result: {passed}/{total} core checks passed")
    print(f"{'='*50}")
    
    if passed == total:
        print("\n🎉 All checks passed! Your Bronze Tier is ready to use.")
        print("\n📝 Quick Start:")
        print("   cd scripts")
        print("   python watchers/filesystem_watcher.py ..")
    else:
        print("\n⚠️  Some checks failed. Please review the errors above.")
        print("   Run 'pip install -r requirements.txt' to install dependencies.")


def main():
    """Main verification function."""
    print("\n" + "="*50)
    print("🤖 AI Employee Bronze Tier - Verification")
    print("="*50)
    
    results = {}
    results['python'] = check_python_version()
    results['dependencies'] = check_dependencies()
    results['vault'] = check_vault_structure()
    results['scripts'] = check_scripts()
    results['imports'] = check_watcher_imports() if results.get('dependencies', False) else False
    
    # Run test only if all other checks pass
    if all(results.values()):
        results['test'] = run_test()
    else:
        print(f"\n⚠️  Skipping file drop test due to failed checks")
        results['test'] = None
    
    print_summary(results)
    
    # Return success if all core checks pass (test is optional)
    core_checks_passed = all([
        results.get('python', False),
        results.get('dependencies', False),
        results.get('vault', False),
        results.get('scripts', False),
        results.get('imports', False),
    ])
    
    return core_checks_passed


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
