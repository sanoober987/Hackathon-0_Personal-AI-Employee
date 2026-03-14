"""
Audit Logger - Comprehensive logging for AI Employee actions.

Logs all actions in JSON format for compliance and debugging.
Log location: logs/audit/YYYY-MM-DD.json

Usage:
    from audit_logger import AuditLogger
    logger = AuditLogger(vault_path)
    logger.log_action("email_send", {"to": "client@example.com"}, "success")
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional


class AuditLogger:
    """Comprehensive audit logging for AI Employee actions."""
    
    def __init__(self, vault_path: str, log_dir: str = 'logs/audit'):
        self.vault_path = Path(vault_path)
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Today's log file
        today = datetime.now().strftime('%Y-%m-%d')
        self.log_file = self.log_dir / f"{today}.json"
        
        # Initialize log file if needed
        if not self.log_file.exists():
            self._init_log_file()
        
        # Setup logging
        self.logger = logging.getLogger('AuditLogger')
        self.logger.setLevel(logging.INFO)
    
    def _init_log_file(self):
        """Initialize new log file with structure."""
        data = {
            "date": datetime.now().isoformat(),
            "version": "1.0",
            "actions": []
        }
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def log_action(
        self,
        action_type: str,
        parameters: Dict[str, Any],
        result: str,
        actor: str = "ai_employee",
        target: Optional[str] = None,
        approval_status: str = "auto",
        approved_by: Optional[str] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Log an action to the audit log.
        
        Args:
            action_type: Type of action (email_send, payment, post, etc.)
            parameters: Action parameters
            result: success, failed, pending
            actor: Who performed the action (ai_employee, human, gmail_watcher, etc.)
            target: Target of action (email address, payment recipient, etc.)
            approval_status: auto, approved, rejected, pending
            approved_by: Human who approved (if applicable)
            error: Error message (if failed)
            metadata: Additional metadata
        
        Returns:
            The logged entry
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "actor": actor,
            "target": target,
            "parameters": parameters,
            "result": result,
            "approval_status": approval_status,
            "approved_by": approved_by,
            "error": error,
            "metadata": metadata or {}
        }
        
        # Load existing log
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            data = {"date": datetime.now().isoformat(), "version": "1.0", "actions": []}
        
        # Add entry
        data["actions"].append(entry)
        
        # Save log
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Logged action: {action_type} - {result}")
        
        return entry
    
    def log_email(
        self,
        to: str,
        subject: str,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: Optional[str] = None
    ):
        """Log email action."""
        return self.log_action(
            action_type="email_send",
            parameters={"to": to, "subject": subject},
            result=result,
            target=to,
            approval_status=approval_status,
            approved_by=approved_by
        )
    
    def log_payment(
        self,
        amount: float,
        recipient: str,
        reference: str,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: Optional[str] = None
    ):
        """Log payment action."""
        return self.log_action(
            action_type="payment",
            parameters={
                "amount": amount,
                "reference": reference
            },
            result=result,
            target=recipient,
            approval_status=approval_status,
            approved_by=approved_by
        )
    
    def log_social_post(
        self,
        platform: str,
        content: str,
        result: str = "success",
        approval_status: str = "approved",
        approved_by: Optional[str] = None
    ):
        """Log social media post."""
        return self.log_action(
            action_type=f"social_post_{platform}",
            parameters={"content": content[:100]},  # Truncate for log
            result=result,
            target=platform,
            approval_status=approval_status,
            approved_by=approved_by
        )
    
    def log_invoice(
        self,
        invoice_id: int,
        customer: str,
        amount: float,
        result: str = "success"
    ):
        """Log invoice creation in Odoo."""
        return self.log_action(
            action_type="odoo_invoice_create",
            parameters={
                "invoice_id": invoice_id,
                "customer": customer,
                "amount": amount
            },
            result=result,
            target=customer
        )
    
    def log_task_complete(
        self,
        task: str,
        iterations: int,
        result: str = "success"
    ):
        """Log Ralph Wiggum loop task completion."""
        return self.log_action(
            action_type="ralph_task_complete",
            parameters={
                "task": task,
                "iterations": iterations
            },
            result=result,
            actor="ralph_wiggum"
        )
    
    def get_today_summary(self) -> Dict:
        """Get summary of today's actions."""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            return {"error": "No log file found"}
        
        actions = data.get("actions", [])
        
        # Count by type
        by_type = {}
        by_result = {}
        by_actor = {}
        
        for action in actions:
            action_type = action.get("action_type", "unknown")
            result = action.get("result", "unknown")
            actor = action.get("actor", "unknown")
            
            by_type[action_type] = by_type.get(action_type, 0) + 1
            by_result[result] = by_result.get(result, 0) + 1
            by_actor[actor] = by_actor.get(actor, 0) + 1
        
        return {
            "date": data.get("date"),
            "total_actions": len(actions),
            "by_type": by_type,
            "by_result": by_result,
            "by_actor": by_actor,
            "success_rate": f"{by_result.get('success', 0) / len(actions) * 100:.1f}%" if actions else "N/A"
        }
    
    def export_logs(self, output_path: str, start_date: str = None, end_date: str = None):
        """Export logs to a file with optional date filtering."""
        # Collect all log files
        all_actions = []
        
        for log_file in sorted(self.log_dir.glob("*.json")):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    all_actions.extend(data.get("actions", []))
            except:
                continue
        
        # Filter by date if specified
        if start_date or end_date:
            filtered = []
            for action in all_actions:
                timestamp = action.get("timestamp", "")[:10]
                if start_date and timestamp < start_date:
                    continue
                if end_date and timestamp > end_date:
                    continue
                filtered.append(action)
            all_actions = filtered
        
        # Export
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "total_actions": len(all_actions),
            "actions": all_actions
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return output_path


# Global logger instance
_audit_logger = None


def get_audit_logger(vault_path: str) -> AuditLogger:
    """Get or create global audit logger."""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger(vault_path)
    return _audit_logger
