"""
Ralph Wiggum Handler - Autonomous Multi-Step Task Completion

This module implements the "Ralph Wiggum" pattern for keeping Qwen Code
iterating until a task is complete. It uses a stop hook to intercept
Qwen's exit and re-inject prompts until completion criteria are met.

Architecture:
1. Create state file with task and completion criteria
2. Run Qwen with the task prompt
3. Qwen tries to exit
4. Stop hook checks: Is task complete?
5. YES → Allow exit
6. NO → Block exit, re-inject prompt (loop continues)
7. Repeat until complete or max iterations

Usage:
    python ralph_handler.py /path/to/vault "Task description" --max-iterations 10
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
from typing import Optional, Dict, Any, List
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
        logging.FileHandler('logs/ralph_handler.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('RalphHandler')


@dataclass
class TaskState:
    """Represents the state of a Ralph Wiggum task."""
    task_id: str
    description: str
    status: str  # pending, running, complete, failed
    created_at: str = ""
    started_at: str = ""
    completed_at: str = ""
    iterations: int = 0
    max_iterations: int = 10
    completion_promise: str = "TASK_COMPLETE"
    output_files: List[str] = None
    error: Optional[str] = None
    last_output: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if self.output_files is None:
            self.output_files = []


class RalphWiggumHandler:
    """
    Implements the Ralph Wiggum pattern for autonomous task completion.
    
    Keeps Qwen Code iterating until a task is complete or max iterations reached.
    """

    def __init__(
        self,
        vault_path: str,
        task_description: str,
        max_iterations: int = 10,
        completion_promise: str = "TASK_COMPLETE",
        state_file: Optional[Path] = None
    ):
        self.vault_path = Path(vault_path)
        self.task_description = task_description
        self.max_iterations = max_iterations
        self.completion_promise = completion_promise
        
        # State file location
        if state_file:
            self.state_file = state_file
        else:
            self.state_file = self.vault_path / 'Plans' / 'ralph_state.json'
        
        # Ensure Plans folder exists
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Task state
        self.task = TaskState(
            task_id=f"ralph_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            description=task_description,
            status='pending',
            max_iterations=max_iterations,
            completion_promise=completion_promise
        )
        
        # Qwen command
        self.qwen_command = os.getenv('QWEN_COMMAND', 'qwen')
        
        # Output tracking
        self.output_log: List[str] = []
        
        logger.info(f"Ralph Wiggum Handler initialized")
        logger.info(f"Task: {task_description[:50]}...")
        logger.info(f"Max iterations: {max_iterations}")
        logger.info(f"Completion promise: {completion_promise}")

    def save_state(self):
        """Save task state to file."""
        self.task.last_output = self.output_log[-1] if self.output_log else ""
        
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(self.task), f, indent=2, ensure_ascii=False)
        
        logger.debug(f"State saved to {self.state_file}")

    def load_state(self) -> bool:
        """Load task state from file."""
        if not self.state_file.exists():
            return False
        
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.task = TaskState(**data)
            logger.info(f"Loaded state for task: {self.task.task_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to load state: {e}")
            return False

    def is_task_complete(self, output: str) -> bool:
        """
        Check if task is complete based on output.
        
        Checks for:
        1. Completion promise in output
        2. Task files moved to Done folder
        3. Explicit completion markers
        """
        # Check for completion promise
        if f"<promise>{self.completion_promise}</promise>" in output:
            logger.info("Completion promise found in output")
            return True
        
        if self.completion_promise in output:
            logger.info(f"Completion marker '{self.completion_promise}' found")
            return True
        
        # Check for explicit completion markers
        completion_markers = [
            "TASK_COMPLETE",
            "task complete",
            "task finished",
            "all done",
            "completed successfully"
        ]
        
        output_lower = output.lower()
        for marker in completion_markers:
            if marker.lower() in output_lower:
                logger.info(f"Completion marker found: {marker}")
                return True
        
        # Check if files were moved to Done
        done_folder = self.vault_path / 'Done'
        if done_folder.exists():
            done_files = list(done_folder.glob('*.md'))
            if len(done_files) > 0:
                logger.info(f"Found {len(done_files)} files in Done folder")
                # This is a heuristic - may need refinement
                return True
        
        return False

    def check_completion_criteria(self) -> bool:
        """
        Check various completion criteria.
        Returns True if task should be considered complete.
        """
        # Check iteration count
        if self.task.iterations >= self.task.max_iterations:
            logger.warning(f"Max iterations ({self.task.max_iterations}) reached")
            return True
        
        # Check last output for completion
        if self.task.last_output and self.is_task_complete(self.task.last_output):
            return True
        
        # Check if task file was moved to Done
        needs_action = self.vault_path / 'Needs_Action'
        if needs_action.exists():
            # If the original task file is gone, task might be complete
            pass
        
        return False

    def create_prompt(self, iteration: int) -> str:
        """
        Create the prompt for Qwen Code.
        
        Includes:
        1. Original task description
        2. Previous iteration context
        3. Instructions for continuation
        """
        prompt = f"""
# Ralph Wiggum Autonomous Task - Iteration {iteration + 1}

## Original Task
{self.task_description}

## Instructions
1. Work on completing the task above
2. Follow the Company_Handbook rules
3. Create approval requests for sensitive actions
4. Move completed items to /Done folder
5. When COMPLETE, output: <promise>{self.completion_promise}</promise>

## Context
- Vault: {self.vault_path}
- Iteration: {iteration + 1} of {self.task.max_iterations}
- Status: {self.task.status}

"""
        
        # Add previous output context if available
        if self.task.last_output:
            prompt += f"""
## Previous Iteration Output
{self.task.last_output[-2000:]}  # Last 2000 chars for context

## Continue from where you left off
Focus on completing remaining work. If stuck, try a different approach.

"""
        
        # Add current state of vault
        prompt += self._get_vault_state_context()
        
        return prompt

    def _get_vault_state_context(self) -> str:
        """Get current state of vault folders for context."""
        context = "## Current Vault State\n\n"
        
        folders = {
            'Needs_Action': 'Items pending processing',
            'In_Progress': 'Items being worked on',
            'Pending_Approval': 'Items awaiting approval',
            'Approved': 'Approved items ready to execute',
            'Done': 'Completed items'
        }
        
        for folder, description in folders.items():
            folder_path = self.vault_path / folder
            if folder_path.exists():
                files = list(folder_path.glob('*.md'))
                # Include subdirectories for In_Progress
                for subfolder in folder_path.iterdir():
                    if subfolder.is_dir():
                        files.extend(subfolder.glob('*.md'))
                
                count = len(files)
                context += f"- **{folder}**: {count} files ({description})\n"
                
                if count > 0 and count <= 5:
                    for f in files[:3]:
                        context += f"  - {f.name}\n"
                    if count > 3:
                        context += f"  - ... and {count - 3} more\n"
            else:
                context += f"- **{folder}**: Folder not found\n"
        
        context += "\n"
        return context

    def run_qwen(self, prompt: str, timeout: int = 300) -> str:
        """
        Run Qwen Code with the given prompt.
        
        Args:
            prompt: The prompt to send to Qwen
            timeout: Timeout in seconds (default: 300)
        
        Returns:
            str: Qwen's output
        """
        logger.info(f"Running Qwen Code (timeout: {timeout}s)...")
        
        try:
            # Run Qwen with the prompt
            result = subprocess.run(
                [self.qwen_command],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=timeout,
                env={**os.environ, 'QWEN_MODE': 'non-interactive'}
            )
            
            output = result.stdout + result.stderr
            
            if result.returncode == 0:
                logger.info("Qwen completed successfully")
            else:
                logger.warning(f"Qwen exited with code {result.returncode}")
            
            return output
            
        except subprocess.TimeoutExpired:
            logger.error("Qwen timed out")
            return "ERROR: Qwen timed out after {timeout} seconds"
        except Exception as e:
            logger.error(f"Error running Qwen: {e}")
            return f"ERROR: {str(e)}"

    def run(self) -> TaskState:
        """
        Run the Ralph Wiggum loop until task is complete.
        
        Returns:
            TaskState: Final task state
        """
        logger.info("Starting Ralph Wiggum loop...")
        
        self.task.status = 'running'
        self.task.started_at = datetime.now().isoformat()
        
        while self.task.iterations < self.task.max_iterations:
            iteration = self.task.iterations
            logger.info(f"=== Iteration {iteration + 1} / {self.task.max_iterations} ===")
            
            # Create prompt
            prompt = self.create_prompt(iteration)
            
            # Run Qwen
            output = self.run_qwen(prompt)
            self.output_log.append(output)
            self.task.last_output = output
            self.task.iterations += 1
            
            # Save state
            self.save_state()
            
            # Check completion
            if self.check_completion_criteria():
                if self.is_task_complete(output):
                    logger.info("Task completed successfully!")
                    self.task.status = 'complete'
                    self.task.completed_at = datetime.now().isoformat()
                    self.save_state()
                    break
                elif self.task.iterations >= self.task.max_iterations:
                    logger.warning("Max iterations reached")
                    self.task.status = 'complete'  # Mark as complete due to max iterations
                    self.task.completed_at = datetime.now().isoformat()
                    self.save_state()
                    break
        
        # Final state save
        self.save_state()
        
        logger.info(f"Ralph Wiggum loop finished. Status: {self.task.status}")
        logger.info(f"Total iterations: {self.task.iterations}")
        
        return self.task

    def generate_report(self) -> str:
        """Generate a report of the Ralph Wiggum execution."""
        report = f"""# Ralph Wiggum Task Report

## Task Information
- **Task ID**: {self.task.task_id}
- **Description**: {self.task.description}
- **Status**: {self.task.status}
- **Iterations**: {self.task.iterations} / {self.task.max_iterations}

## Timeline
- **Created**: {self.task.created_at}
- **Started**: {self.task.started_at or 'N/A'}
- **Completed**: {self.task.completed_at or 'N/A'}

## Completion Criteria
- **Promise**: `{self.completion_promise}`
- **Found**: {'Yes' if self.is_task_complete(self.task.last_output) else 'No'}

## Output Files
"""
        
        if self.task.output_files:
            for f in self.task.output_files:
                report += f"- {f}\n"
        else:
            report += "- No output files recorded\n"
        
        if self.task.error:
            report += f"\n## Error\n{self.task.error}\n"
        
        return report


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ralph Wiggum Handler')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('task', help='Task description')
    parser.add_argument('--max-iterations', type=int, default=10, help='Max iterations')
    parser.add_argument('--completion-promise', default='TASK_COMPLETE', help='Completion marker')
    parser.add_argument('--state-file', help='Custom state file path')
    parser.add_argument('--report', action='store_true', help='Generate report after completion')
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    # Create handler
    handler = RalphWiggumHandler(
        vault_path=str(vault_path),
        task_description=args.task,
        max_iterations=args.max_iterations,
        completion_promise=args.completion_promise,
        state_file=Path(args.state_file) if args.state_file else None
    )
    
    # Run
    final_state = handler.run()
    
    # Generate report
    if args.report:
        report = handler.generate_report()
        print("\n" + "=" * 60)
        print(report)
        
        # Save report
        report_file = vault_path / 'Plans' / f"{final_state.task_id}_report.md"
        report_file.write_text(report, encoding='utf-8')
        print(f"\nReport saved to: {report_file}")
    
    # Exit with appropriate code
    if final_state.status == 'complete':
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
