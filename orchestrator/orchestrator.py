"""
Orchestrator - Master Process for AI Employee FTE

This is the central coordination component that:
1. Monitors all watcher output folders
2. Triggers Qwen Code reasoning loops
3. Manages approval workflows
4. Executes MCP actions after approval
5. Updates Dashboard.md
6. Coordinates task lifecycle (Needs_Action → In_Progress → Done)

Usage:
    python orchestrator.py /path/to/vault [--daemon]
"""

import os
import sys
import json
import time
import logging
import subprocess
import signal
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/orchestrator.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('Orchestrator')


@dataclass
class TaskState:
    """Represents the state of a task."""
    task_id: str
    source_file: Path
    status: str  # pending, in_progress, awaiting_approval, approved, done, rejected
    assigned_agent: Optional[str] = None
    created_at: str = ""
    updated_at: str = ""
    plan_file: Optional[Path] = None
    approval_file: Optional[Path] = None
    iterations: int = 0
    error: Optional[str] = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()


class Orchestrator:
    """
    Central orchestrator for AI Employee FTE.
    
    Coordinates watchers, Qwen Code reasoning, approval workflows, and MCP actions.
    """

    def __init__(self, vault_path: str, daemon: bool = False):
        self.vault_path = Path(vault_path)
        self.daemon = daemon
        
        # Vault folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.briefings = self.vault_path / 'Briefings'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure all folders exist
        self._ensure_folders()
        
        # State tracking
        self.active_tasks: Dict[str, TaskState] = {}
        self.processed_files: set = set()
        
        # Configuration
        self.check_interval = int(os.getenv('ORCHESTRATOR_CHECK_INTERVAL', '30'))
        self.max_iterations = int(os.getenv('RALPH_MAX_ITERATIONS', '10'))
        self.qwen_command = os.getenv('QWEN_COMMAND', 'qwen')
        
        # Audit logger
        self.audit_log_path = self.vault_path.parent / 'logs' / 'audit'
        self.audit_log_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Orchestrator initialized for vault: {self.vault_path}")
        logger.info(f"Daemon mode: {self.daemon}")
        logger.info(f"Check interval: {self.check_interval}s")

    def _ensure_folders(self):
        """Ensure all required vault folders exist."""
        folders = [
            self.inbox, self.needs_action, self.in_progress,
            self.pending_approval, self.approved, self.rejected,
            self.done, self.plans, self.briefings, self.logs
        ]
        for folder in folders:
            folder.mkdir(parents=True, exist_ok=True)
            # Create .gitkeep to preserve empty folders in git
            gitkeep = folder / '.gitkeep'
            if not gitkeep.exists():
                gitkeep.touch()

    def _log_audit(self, action: str, details: Dict[str, Any]):
        """Log action to audit log."""
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "action": action,
            **details
        }
        
        # Append to today's audit log
        today = datetime.now().strftime('%Y-%m-%d')
        audit_file = self.audit_log_path / f"{today}.json"
        
        try:
            if audit_file.exists():
                with open(audit_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = {"date": today, "entries": []}
            
            data["entries"].append(log_entry)
            
            with open(audit_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to write audit log: {e}")

    def scan_needs_action(self) -> List[Path]:
        """Scan Needs_Action folder for new files."""
        new_files = []
        
        for file in self.needs_action.glob('*.md'):
            if file.name not in self.processed_files:
                # Check if file is being written to
                try:
                    initial_size = file.stat().st_size
                    time.sleep(0.5)
                    current_size = file.stat().st_size
                    if initial_size == current_size:
                        new_files.append(file)
                        logger.info(f"Found new action file: {file.name}")
                except Exception as e:
                    logger.debug(f"Error checking file {file.name}: {e}")
        
        return new_files

    def claim_task(self, file: Path, agent: str = "orchestrator") -> TaskState:
        """
        Claim a task by moving it to In_Progress.
        Implements claim-by-move rule for task ownership.
        """
        task_id = file.stem
        agent_folder = self.in_progress / agent
        agent_folder.mkdir(parents=True, exist_ok=True)
        
        # Move file to agent's in-progress folder
        dest = agent_folder / file.name
        try:
            file.rename(dest)
            logger.info(f"Claimed task: {task_id} → {agent}/")
            
            task = TaskState(
                task_id=task_id,
                source_file=dest,
                status='in_progress',
                assigned_agent=agent
            )
            self.active_tasks[task_id] = task
            
            self._log_audit("task_claimed", {
                "task_id": task_id,
                "agent": agent,
                "source": str(file),
                "destination": str(dest)
            })
            
            return task
        except Exception as e:
            logger.error(f"Failed to claim task {task_id}: {e}")
            raise

    def create_plan(self, task: TaskState, content: str) -> Path:
        """Create a Plan.md file for the task."""
        plan_file = self.plans / f"PLAN_{task.task_id}.md"
        
        plan_content = f"""---
task_id: {task.task_id}
created: {datetime.now().isoformat()}
status: pending
agent: {task.assigned_agent}
---

# Plan for: {task.task_id}

{content}

## Checklist
- [ ] Review task requirements
- [ ] Execute actions
- [ ] Request approval if needed
- [ ] Move to Done when complete

---
*Generated by Orchestrator*
"""
        plan_file.write_text(plan_content, encoding='utf-8')
        task.plan_file = plan_file
        
        logger.info(f"Created plan: {plan_file.name}")
        return plan_file

    def create_approval_request(self, task: TaskState, action_type: str, details: Dict) -> Path:
        """Create an approval request file."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        approval_file = self.pending_approval / f"APPROVAL_{task.task_id}_{timestamp}.md"
        
        content = f"""---
type: approval_request
task_id: {task.task_id}
action: {action_type}
created: {datetime.now().isoformat()}
status: pending
---

# Approval Required

## Task
{task.task_id}

## Action Type
{action_type}

## Details
{json.dumps(details, indent=2)}

---

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder.

---
*Generated by Orchestrator*
"""
        approval_file.write_text(content, encoding='utf-8')
        task.approval_file = approval_file
        task.status = 'awaiting_approval'
        
        logger.info(f"Created approval request: {approval_file.name}")
        
        self._log_audit("approval_requested", {
            "task_id": task.task_id,
            "action_type": action_type,
            "details": details
        })
        
        return approval_file

    def check_approvals(self) -> List[Path]:
        """Check Approved folder for files ready to execute."""
        approved_files = list(self.approved.glob('*.md'))
        return approved_files

    def execute_mcp_action(self, approval_file: Path) -> bool:
        """
        Execute an MCP action based on approved request.
        Returns True if successful.
        """
        try:
            content = approval_file.read_text(encoding='utf-8')
            
            # Parse frontmatter
            action_type = None
            for line in content.split('\n'):
                if line.startswith('action:'):
                    action_type = line.split(':', 1)[1].strip()
                    break
            
            if not action_type:
                logger.error(f"Could not determine action type from {approval_file.name}")
                return False
            
            logger.info(f"Executing MCP action: {action_type}")
            
            # Execute based on action type
            success = False
            if action_type == 'email_send':
                success = self._execute_email_action(approval_file)
            elif action_type == 'linkedin_post':
                success = self._execute_linkedin_action(approval_file)
            elif action_type == 'payment':
                success = self._execute_payment_action(approval_file)
            elif action_type == 'odoo_invoice':
                success = self._execute_odoo_action(approval_file)
            else:
                logger.warning(f"Unknown action type: {action_type}")
                success = True  # Mark as done for unknown types
            
            if success:
                self._log_audit("action_executed", {
                    "action_type": action_type,
                    "file": str(approval_file),
                    "result": "success"
                })
            else:
                self._log_audit("action_executed", {
                    "action_type": action_type,
                    "file": str(approval_file),
                    "result": "failed"
                })
            
            return success
            
        except Exception as e:
            logger.error(f"Error executing MCP action: {e}")
            self._log_audit("action_executed", {
                "file": str(approval_file),
                "result": "error",
                "error": str(e)
            })
            return False

    def _execute_email_action(self, approval_file: Path) -> bool:
        """Execute email send action."""
        # In production, this would call the Email MCP server
        logger.info("Email action executed (simulated)")
        return True

    def _execute_linkedin_action(self, approval_file: Path) -> bool:
        """Execute LinkedIn post action."""
        content = approval_file.read_text(encoding='utf-8')
        
        # Extract post content
        post_content = ""
        for line in content.split('\n'):
            if line.startswith('content:'):
                post_content = line.split(':', 1)[1].strip().strip('"')
                break
        
        if post_content:
            logger.info(f"Would post to LinkedIn: {post_content[:50]}...")
            # In production: call linkedin_watcher.py --post
        return True

    def _execute_payment_action(self, approval_file: Path) -> bool:
        """Execute payment action."""
        logger.info("Payment action executed (simulated)")
        return True

    def _execute_odoo_action(self, approval_file: Path) -> bool:
        """Execute Odoo action."""
        logger.info("Odoo action executed (simulated)")
        return True

    def complete_task(self, task: TaskState):
        """Mark task as complete and move to Done."""
        try:
            # Move source file to Done
            if task.source_file.exists():
                dest = self.done / task.source_file.name
                task.source_file.rename(dest)
            
            # Move plan file to Done if exists
            if task.plan_file and task.plan_file.exists():
                dest = self.done / task.plan_file.name
                task.plan_file.rename(dest)
            
            # Move approval file to Done if exists
            if task.approval_file and task.approval_file.exists():
                dest = self.done / task.approval_file.name
                task.approval_file.rename(dest)
            
            task.status = 'done'
            self.processed_files.add(task.task_id)
            
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]
            
            logger.info(f"Task completed: {task.task_id}")
            
            self._log_audit("task_completed", {
                "task_id": task.task_id,
                "iterations": task.iterations
            })
            
        except Exception as e:
            logger.error(f"Error completing task: {e}")
            task.error = str(e)

    def reject_task(self, task: TaskState, reason: str = ""):
        """Reject a task and move to Rejected."""
        try:
            if task.source_file.exists():
                dest = self.rejected / task.source_file.name
                task.source_file.rename(dest)
            
            task.status = 'rejected'
            
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]
            
            logger.info(f"Task rejected: {task.task_id}")
            
            self._log_audit("task_rejected", {
                "task_id": task.task_id,
                "reason": reason
            })
            
        except Exception as e:
            logger.error(f"Error rejecting task: {e}")

    def trigger_qwen_reasoning(self, task: TaskState) -> str:
        """
        Trigger Qwen Code to process a task.
        Returns the output from Qwen.
        """
        content = task.source_file.read_text(encoding='utf-8')
        
        prompt = f"""
Process this task according to Company_Handbook rules:

{content}

Create a plan and execute. If approval is needed, create a file in Pending_Approval.
When complete, move all files to Done folder.
"""
        
        try:
            # Run Qwen Code with the prompt
            result = subprocess.run(
                [self.qwen_command, prompt],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            task.iterations += 1
            
            if result.returncode == 0:
                logger.info(f"Qwen processed task: {task.task_id}")
                return result.stdout
            else:
                logger.error(f"Qwen error: {result.stderr}")
                task.error = result.stderr
                return ""
                
        except subprocess.TimeoutExpired:
            logger.error(f"Qwen timeout for task: {task.task_id}")
            task.error = "Timeout"
            return ""
        except Exception as e:
            logger.error(f"Error triggering Qwen: {e}")
            task.error = str(e)
            return ""

    def update_dashboard(self):
        """Update Dashboard.md with current status."""
        dashboard = self.vault_path / 'Dashboard.md'
        
        # Count items in each folder
        pending = len(list(self.needs_action.glob('*.md')))
        in_progress = sum(1 for _ in self.in_progress.glob('*/*.md'))
        awaiting_approval = len(list(self.pending_approval.glob('*.md')))
        approved = len(list(self.approved.glob('*.md')))
        done_today = len([f for f in self.done.glob('*.md') 
                         if datetime.fromtimestamp(f.stat().st_mtime).date() == datetime.now().date()])
        
        dashboard_content = f"""---
last_updated: {datetime.now().isoformat()}
status: active
---

# 🏢 AI Employee Dashboard

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

---

## 📊 Quick Status

| Metric | Value | Status |
|--------|-------|--------|
| **Pending Tasks** | {pending} | {'✅ Clear' if pending == 0 else '⚠️ Action needed'} |
| **In Progress** | {in_progress} | {'✅' if in_progress < 5 else '⚠️ High load'} |
| **Awaiting Approval** | {awaiting_approval} | {'✅ Clear' if awaiting_approval == 0 else '⚠️ Review needed'} |
| **Approved (Ready) ** | {approved} | {'✅' if approved == 0 else '⏳ Ready to execute'} |
| **Completed Today** | {done_today} | {'✅' if done_today > 0 else '-'} |

---

## 📬 Quick Links

- [[Business_Goals]] - Q1/Q2 Objectives
- [[Company_Handbook]] - Rules of Engagement
- [/Inbox](file://./Inbox) - Raw incoming items
- [/Needs_Action](file://./Needs_Action) - Items requiring processing
- [/Pending_Approval](file://./Pending_Approval) - Awaiting approval
- [/Done](file://./Done) - Completed tasks

---

## 🔄 Active Tasks

| Task ID | Agent | Status | Iterations |
|---------|-------|--------|------------|
"""
        
        for task_id, task in self.active_tasks.items():
            dashboard_content += f"| {task_id} | {task.assigned_agent} | {task.status} | {task.iterations} |\n"
        
        if not self.active_tasks:
            dashboard_content += "| *No active tasks* | - | - | - |\n"
        
        dashboard_content += f"""
---

## 📝 Recent Activity

*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

---

*Dashboard auto-updates when AI Employee processes tasks*
"""
        
        dashboard.write_text(dashboard_content, encoding='utf-8')
        logger.debug("Dashboard updated")

    def run_cycle(self):
        """Run one orchestration cycle."""
        logger.debug("Running orchestration cycle...")
        
        # 1. Scan for new files in Needs_Action
        new_files = self.scan_needs_action()
        
        for file in new_files:
            try:
                # 2. Claim the task
                task = self.claim_task(file)
                
                # 3. Trigger Qwen reasoning
                self.trigger_qwen_reasoning(task)
                
                # 4. Check if approval was created
                if task.status == 'awaiting_approval':
                    logger.info(f"Task {task.task_id} awaiting approval")
                    continue
                
                # 5. Complete if done
                self.complete_task(task)
                
            except Exception as e:
                logger.error(f"Error processing file {file.name}: {e}")
                self.reject_task(TaskState(
                    task_id=file.stem,
                    source_file=file,
                    status='error',
                    error=str(e)
                ))
        
        # 6. Check for approved actions to execute
        approved_files = self.check_approvals()
        for approval_file in approved_files:
            try:
                logger.info(f"Executing approved action: {approval_file.name}")
                success = self.execute_mcp_action(approval_file)
                
                if success:
                    # Move to Done
                    dest = self.done / approval_file.name
                    approval_file.rename(dest)
                else:
                    # Move to Rejected
                    dest = self.rejected / approval_file.name
                    approval_file.rename(dest)
                    
            except Exception as e:
                logger.error(f"Error executing approved file {approval_file.name}: {e}")
        
        # 7. Update Dashboard
        self.update_dashboard()

    def run(self):
        """Main orchestration loop."""
        logger.info("Starting Orchestrator...")
        
        # Handle shutdown signals
        def signal_handler(sig, frame):
            logger.info("Shutdown signal received")
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        if self.daemon:
            # Continuous daemon mode
            logger.info("Running in daemon mode...")
            while True:
                try:
                    self.run_cycle()
                except Exception as e:
                    logger.error(f"Error in orchestration cycle: {e}")
                
                time.sleep(self.check_interval)
        else:
            # Single cycle mode
            logger.info("Running single cycle...")
            self.run_cycle()
            logger.info("Orchestration cycle complete")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--daemon', action='store_true', help='Run in daemon mode')
    parser.add_argument('--once', action='store_true', help='Run single cycle and exit')
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create and run orchestrator
    daemon = args.daemon or not args.once
    orchestrator = Orchestrator(str(vault_path), daemon=daemon)
    orchestrator.run()


if __name__ == '__main__':
    main()
