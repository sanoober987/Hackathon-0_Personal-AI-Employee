#!/usr/bin/env python3
"""
Bronze Tier Verification Script
Verifies the minimum requirements for Bronze tier completion.

Bronze Tier Requirements (8-12 hours):
- Obsidian vault structure
- At least 1 watcher script
- Qwen can read/write to vault
"""

import os
import sys
from pathlib import Path

# Set UTF-8 encoding for Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

# Checkmarks (use ASCII for Windows compatibility)
CHECK = "OK" if sys.platform == "win32" else "✓"
CROSS = "X" if sys.platform == "win32" else "✗"

def check(condition, message):
    """Check a condition and print result."""
    if condition:
        print(f"{GREEN}{CHECK}{RESET} {message}")
        return True
    else:
        print(f"{RED}{CROSS}{RESET} {message}")
        return False

def verify_bronze_tier():
    """Verify Bronze tier requirements."""
    print("\n" + "="*50)
    print("BRONZE TIER VERIFICATION")
    print("="*50 + "\n")
    
    base_dir = Path(__file__).parent
    vault_dir = base_dir / "AI_Employee_Vault"
    watchers_dir = base_dir / "watchers"
    
    results = []
    
    # Requirement 1: Obsidian Vault Structure
    print("--- Obsidian Vault Structure ---")
    results.append(check(vault_dir.exists(), "AI_Employee_Vault directory exists"))
    
    if vault_dir.exists():
        # Check for standard folders
        folders = ["Inbox", "Needs_Action", "In_Progress", "Done"]
        for folder in folders:
            folder_path = vault_dir / folder
            results.append(check(folder_path.exists(), f"Vault folder '{folder}' exists"))
    
    print()
    
    # Requirement 2: At least 1 Watcher Script
    print("--- Watcher Scripts ---")
    watcher_files = list(watchers_dir.glob("*_watcher.py")) if watchers_dir.exists() else []
    results.append(check(
        len(watcher_files) >= 1,
        f"At least 1 watcher script exists (found: {len(watcher_files)})"
    ))
    
    if watcher_files:
        for w in watcher_files:
            print(f"  - {w.name}")
    
    print()
    
    # Requirement 3: Qwen Read/Write Capability
    print("--- Qwen Integration ---")
    qwen_dir = base_dir / ".qwen"
    results.append(check(qwen_dir.exists(), "Qwen configuration directory exists"))
    
    skills_lock = base_dir / "skills-lock.json"
    results.append(check(skills_lock.exists(), "skills-lock.json exists"))
    
    # Check if Qwen can write to vault
    test_file = vault_dir / "Inbox" / "_bronze_test.md" if vault_dir.exists() else None
    if test_file and test_file.parent.exists():
        try:
            test_file.write_text("# Bronze Test\nThis is a test file.\n")
            results.append(check(True, "Qwen can write to vault (test file created)"))
            # Clean up
            test_file.unlink()
        except Exception as e:
            results.append(check(False, f"Qwen write test failed: {e}"))
    else:
        results.append(check(False, "Cannot test Qwen write capability"))
    
    print()
    
    # Summary
    print("="*50)
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"RESULTS: {passed}/{total} checks passed ({percentage:.1f}%)")
    
    if all(results):
        print(f"\n{GREEN}🎉 BRONZE TIER VERIFIED!{RESET}")
        print("All Bronze tier requirements are met.")
        return 0
    else:
        print(f"\n{RED}❌ BRONZE TIER NOT COMPLETE{RESET}")
        print("Some requirements are missing.")
        return 1

if __name__ == "__main__":
    sys.exit(verify_bronze_tier())
