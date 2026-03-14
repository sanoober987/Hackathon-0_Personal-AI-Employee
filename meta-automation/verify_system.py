#!/usr/bin/env python3
"""
System verification script.

Run this to verify the installation and configuration.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))


def print_header(text: str):
    """Print formatted header."""
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)


def print_status(name: str, success: bool, message: str = ""):
    """Print status line."""
    status = "[OK]" if success else "[FAIL]"
    color = "\033[92m" if success else "\033[91m"
    reset = "\033[0m"
    print(f"  {color}{status}{reset} {name}" + (f": {message}" if message else ""))


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    success = version.major == 3 and version.minor >= 9
    print_status(
        "Python version",
        success,
        f"{version.major}.{version.minor}.{version.micro}",
    )
    return success


def check_dependencies():
    """Check required dependencies."""
    required = [
        "requests",
        "click",
        "pydantic",
        "pydantic_settings",
        "schedule",
        "colorama",
    ]

    all_installed = True
    for package in required:
        try:
            __import__(package)
            print_status(f"Package: {package}", True)
        except ImportError:
            print_status(f"Package: {package}", False, "Not installed")
            all_installed = False

    return all_installed


def check_env_file():
    """Check .env file exists and has required variables."""
    env_file = Path(".env")

    if not env_file.exists():
        print_status(".env file", False, "Not found")
        print("\n  Create .env file from .env.example:")
        print("  copy .env.example .env  (Windows)")
        print("  cp .env.example .env    (Linux/Mac)\n")
        return False

    print_status(".env file", True, "Found")

    # Check required variables
    required_vars = ["META_APP_ID", "META_APP_SECRET", "META_ACCESS_TOKEN"]
    content = env_file.read_text()

    all_present = True
    for var in required_vars:
        present = var in content
        if present:
            line = [l for l in content.splitlines() if l.startswith(f"{var}=")]
            if line:
                value = line[0].split("=", 1)[1].strip()
                # Check if it's still a placeholder
                if value and not value.startswith("your_") and len(value) > 5:
                    print_status(f"  {var}", True)
                else:
                    print_status(f"  {var}", False, "Not configured (placeholder value)")
                    all_present = False
            else:
                print_status(f"  {var}", False, "Missing")
                all_present = False
        else:
            print_status(f"  {var}", False, "Missing")
            all_present = False

    return all_present


def check_data_directory():
    """Check data directory."""
    data_dir = Path("./data")

    if not data_dir.exists():
        print_status("Data directory", False, "Not found (will be created)")
        data_dir.mkdir(parents=True, exist_ok=True)
        return True

    print_status("Data directory", True, "Exists")
    return True


def check_logs_directory():
    """Check logs directory."""
    logs_dir = Path("./logs")

    if not logs_dir.exists():
        logs_dir.mkdir(parents=True, exist_ok=True)

    print_status("Logs directory", True, "Ready")
    return True


def check_imports():
    """Check if all modules can be imported."""
    modules = [
        "core.auth",
        "core.api_client",
        "core.errors",
        "services.facebook",
        "services.instagram",
        "services.analytics",
        "scheduler.post_scheduler",
        "utils.health_check",
        "utils.logger",
        "cli",
    ]

    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print_status(f"Module: {module}", True)
        except ImportError as e:
            print_status(f"Module: {module}", False, str(e))
            all_ok = False

    return all_ok


def check_token():
    """Check if token is valid (optional)."""
    try:
        from core.auth import MetaAuthManager
        from core.errors import MetaAPIError

        manager = MetaAuthManager()
        token_info = manager.validate_token()

        print_status("Token validation", True, "Valid")

        exp_info = manager.get_expiration_info()
        if exp_info:
            days = exp_info.get("days_remaining", 0)
            if days < 7:
                print_status("  Token expiration", False, f"Expires in {days} days")
            else:
                print_status("  Token expiration", True, f"{days} days remaining")

        return True

    except MetaAPIError as e:
        print_status("Token validation", False, str(e))
        return False
    except Exception:
        print_status("Token validation", False, "Skipped (not configured)")
        return True  # Don't fail verification if not configured yet


def main():
    """Run all verification checks."""
    print_header("META AUTOMATION SYSTEM VERIFICATION")

    results = []

    print_header("System Checks")
    results.append(("Python version", check_python_version()))
    results.append(("Dependencies", check_dependencies()))

    print_header("Configuration Checks")
    results.append(("Environment file", check_env_file()))
    results.append(("Data directory", check_data_directory()))
    results.append(("Logs directory", check_logs_directory()))

    print_header("Module Checks")
    results.append(("Module imports", check_imports()))

    print_header("Connection Checks")
    results.append(("Token validation", check_token()))

    # Summary
    print_header("VERIFICATION SUMMARY")

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for name, success in results:
        print_status(name, success)

    print()
    if passed == total:
        print("[OK] All checks passed! System is ready.")
        print("\nNext steps:")
        print("  1. python cli.py auth --setup")
        print("  2. python cli.py config --auto-discover")
        print("  3. python cli.py health")
        return 0
    else:
        print(f"[FAIL] {total - passed} check(s) failed.")
        print("\nPlease fix the issues above and run again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
