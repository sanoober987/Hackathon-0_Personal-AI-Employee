#!/usr/bin/env python3
"""
Meta Graph API Automation System - Main Entry Point

This is the main entry point for running the automation system.
"""

import sys
from pathlib import Path

# Ensure we're in the right directory
sys.path.insert(0, str(Path(__file__).parent))

from cli import cli

if __name__ == "__main__":
    cli()
