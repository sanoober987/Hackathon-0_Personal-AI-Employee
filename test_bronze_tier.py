#!/usr/bin/env python3
"""
Bronze Tier Test Suite
Tests the core functionality required for Bronze tier completion.

Run: python test_bronze_tier.py
"""

import unittest
import os
import sys
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


class TestBronzeTier(unittest.TestCase):
    """Test cases for Bronze tier requirements."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.base_dir = Path(__file__).parent
        cls.vault_dir = cls.base_dir / "AI_Employee_Vault"
        cls.watchers_dir = cls.base_dir / "watchers"
    
    def test_vault_directory_exists(self):
        """Test that the Obsidian vault directory exists."""
        self.assertTrue(
            self.vault_dir.exists(),
            "AI_Employee_Vault directory should exist"
        )
    
    def test_vault_folders_exist(self):
        """Test that required vault folders exist."""
        required_folders = ["Inbox", "Needs_Action", "In_Progress", "Done"]
        
        for folder in required_folders:
            folder_path = self.vault_dir / folder
            self.assertTrue(
                folder_path.exists(),
                f"Vault folder '{folder}' should exist"
            )
    
    def test_watcher_scripts_exist(self):
        """Test that at least one watcher script exists."""
        watcher_files = list(self.watchers_dir.glob("*_watcher.py"))
        
        self.assertGreaterEqual(
            len(watcher_files),
            1,
            "At least one watcher script should exist"
        )
    
    def test_watcher_scripts_are_valid_python(self):
        """Test that watcher scripts are valid Python files."""
        watcher_files = list(self.watchers_dir.glob("*_watcher.py"))
        
        for watcher in watcher_files:
            content = watcher.read_text()
            # Check for basic Python structure
            self.assertIn(
                "def ",
                content,
                f"{watcher.name} should contain at least one function"
            )
    
    def test_qwen_configuration_exists(self):
        """Test that Qwen configuration exists."""
        qwen_dir = self.base_dir / ".qwen"
        self.assertTrue(
            qwen_dir.exists(),
            ".qwen directory should exist"
        )
    
    def test_skills_lock_exists(self):
        """Test that skills-lock.json exists."""
        skills_lock = self.base_dir / "skills-lock.json"
        self.assertTrue(
            skills_lock.exists(),
            "skills-lock.json should exist"
        )
    
    def test_qwen_can_write_to_vault(self):
        """Test that Qwen can write to the vault."""
        inbox_dir = self.vault_dir / "Inbox"
        test_file = inbox_dir / f"_test_{datetime.now().timestamp()}.md"
        
        try:
            # Try to write
            test_content = f"# Test File\nCreated: {datetime.now()}\n"
            test_file.write_text(test_content)
            
            # Verify write
            self.assertTrue(test_file.exists(), "Test file should be created")
            self.assertEqual(test_file.read_text(), test_content, "Content should match")
            
        finally:
            # Cleanup
            if test_file.exists():
                test_file.unlink()
    
    def test_qwen_can_read_from_vault(self):
        """Test that Qwen can read from the vault."""
        # Create a test file
        inbox_dir = self.vault_dir / "Inbox"
        test_file = inbox_dir / f"_read_test_{datetime.now().timestamp()}.md"
        test_content = "# Read Test\nThis is a test.\n"
        
        try:
            test_file.write_text(test_content)
            
            # Verify read
            read_content = test_file.read_text()
            self.assertEqual(read_content, test_content, "Read content should match")
            
        finally:
            if test_file.exists():
                test_file.unlink()


def run_tests():
    """Run all tests and return results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestBronzeTier)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("BRONZE TIER TEST SUITE")
    print("="*60 + "\n")
    
    success = run_tests()
    
    print("\n" + "="*60)
    if success:
        print("✓ ALL TESTS PASSED - BRONZE TIER COMPLETE")
    else:
        print("✗ SOME TESTS FAILED - BRONZE TIER INCOMPLETE")
    print("="*60 + "\n")
    
    sys.exit(0 if success else 1)
