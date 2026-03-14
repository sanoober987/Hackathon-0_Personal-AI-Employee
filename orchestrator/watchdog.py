"""
Watchdog - Health Monitor for AI Employee FTE

This process monitors all critical components and:
1. Checks if watchers are running
2. Auto-restarts failed processes
3. Alerts on repeated failures
4. Monitors system resources
5. Sends health notifications

Usage:
    python watchdog.py /path/to/vault [--daemon]
"""

import os
import sys
import time
import json
import logging
import subprocess
import signal
import psutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional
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
        logging.FileHandler('logs/watchdog.log', encoding='utf-8')
    ]
)
logger = logging.getLogger('Watchdog')


@dataclass
class ProcessInfo:
    """Information about a monitored process."""
    name: str
    command: List[str]
    pid: Optional[int] = None
    start_time: Optional[datetime] = None
    restart_count: int = 0
    last_restart: Optional[datetime] = None
    status: str = 'stopped'  # running, stopped, failed
    error: Optional[str] = None


class Watchdog:
    """
    Health monitor for AI Employee FTE processes.
    
    Monitors watchers, orchestrator, and other critical processes.
    Auto-restarts failed processes and alerts on issues.
    """

    def __init__(self, vault_path: str, daemon: bool = True):
        self.vault_path = Path(vault_path)
        self.daemon = daemon
        
        # Process registry
        self.processes: Dict[str, ProcessInfo] = {}
        self.process_handles: Dict[str, subprocess.Popen] = {}
        
        # Configuration
        self.check_interval = int(os.getenv('WATCHDOG_CHECK_INTERVAL', '30'))
        self.max_restarts = int(os.getenv('WATCHDOG_MAX_RESTARTS', '5'))
        self.restart_cooldown = int(os.getenv('WATCHDOG_RESTART_COOLDOWN', '300'))  # 5 minutes
        self.health_log_path = Path(os.getenv('HEALTH_LOG_PATH', 'logs/health.json'))
        
        # Alert thresholds
        self.cpu_threshold = float(os.getenv('CPU_ALERT_THRESHOLD', '90.0'))
        self.memory_threshold = float(os.getenv('MEMORY_ALERT_THRESHOLD', '90.0'))
        self.disk_threshold = float(os.getenv('DISK_ALERT_THRESHOLD', '95.0'))
        
        # State
        self.running = True
        self.alerts: List[Dict] = []
        
        # Register default processes
        self._register_default_processes()
        
        logger.info(f"Watchdog initialized for vault: {self.vault_path}")
        logger.info(f"Monitoring {len(self.processes)} processes")

    def _register_default_processes(self):
        """Register default processes to monitor."""
        python = sys.executable or 'python'
        
        # File System Watcher
        self.register_process(
            name='filesystem_watcher',
            command=[python, 'watchers/filesystem_watcher.py', str(self.vault_path), 'drop_folder']
        )
        
        # Gmail Watcher (if credentials exist)
        if (Path('crendentials.json').exists() or Path('credentials.json').exists()):
            self.register_process(
                name='gmail_watcher',
                command=[python, 'watchers/gmail_watcher.py', str(self.vault_path)]
            )
        
        # LinkedIn Watcher
        self.register_process(
            name='linkedin_watcher',
            command=[python, 'watchers/linkedin_watcher.py', str(self.vault_path)]
        )
        
        # WhatsApp Watcher
        self.register_process(
            name='whatsapp_watcher',
            command=[python, 'watchers/whatsapp_watcher.py', str(self.vault_path)]
        )
        
        # Orchestrator
        self.register_process(
            name='orchestrator',
            command=[python, 'orchestrator/orchestrator.py', str(self.vault_path), '--daemon']
        )

    def register_process(self, name: str, command: List[str]):
        """Register a process for monitoring."""
        self.processes[name] = ProcessInfo(name=name, command=command)
        logger.info(f"Registered process: {name}")

    def unregister_process(self, name: str):
        """Unregister a process from monitoring."""
        if name in self.processes:
            del self.processes[name]
            logger.info(f"Unregistered process: {name}")

    def start_process(self, name: str) -> bool:
        """Start a monitored process."""
        if name not in self.processes:
            logger.error(f"Unknown process: {name}")
            return False
        
        proc_info = self.processes[name]
        
        # Check restart cooldown
        if proc_info.last_restart:
            cooldown_end = proc_info.last_restart + timedelta(seconds=self.restart_cooldown)
            if datetime.now() < cooldown_end:
                logger.warning(f"Process {name} in restart cooldown")
                return False
        
        # Check max restarts
        if proc_info.restart_count >= self.max_restarts:
            logger.error(f"Process {name} exceeded max restarts ({self.max_restarts})")
            self.send_alert('critical', f"Process {name} exceeded max restarts")
            return False
        
        try:
            logger.info(f"Starting process: {name}")
            logger.info(f"Command: {' '.join(proc_info.command)}")
            
            # Start process
            handle = subprocess.Popen(
                proc_info.command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=Path.cwd()
            )
            
            proc_info.pid = handle.pid
            proc_info.start_time = datetime.now()
            proc_info.status = 'running'
            proc_info.error = None
            self.process_handles[name] = handle
            
            logger.info(f"Process {name} started with PID {handle.pid}")
            
            self._log_health_event('process_started', {
                'name': name,
                'pid': handle.pid
            })
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start process {name}: {e}")
            proc_info.status = 'failed'
            proc_info.error = str(e)
            
            self._log_health_event('process_failed', {
                'name': name,
                'error': str(e)
            })
            
            return False

    def stop_process(self, name: str) -> bool:
        """Stop a monitored process."""
        if name not in self.process_handles:
            logger.warning(f"Process {name} not running")
            return False
        
        try:
            handle = self.process_handles[name]
            proc_info = self.processes[name]
            
            logger.info(f"Stopping process: {name} (PID {handle.pid})")
            
            # Try graceful shutdown
            handle.terminate()
            try:
                handle.wait(timeout=10)
            except subprocess.TimeoutExpired:
                logger.warning(f"Process {name} didn't terminate gracefully, killing...")
                handle.kill()
                handle.wait()
            
            proc_info.status = 'stopped'
            proc_info.pid = None
            
            del self.process_handles[name]
            
            logger.info(f"Process {name} stopped")
            
            self._log_health_event('process_stopped', {'name': name})
            
            return True
            
        except Exception as e:
            logger.error(f"Error stopping process {name}: {e}")
            return False

    def restart_process(self, name: str) -> bool:
        """Restart a process."""
        logger.info(f"Restarting process: {name}")
        
        # Stop if running
        if name in self.process_handles:
            self.stop_process(name)
        
        # Update restart tracking
        proc_info = self.processes[name]
        proc_info.restart_count += 1
        proc_info.last_restart = datetime.now()
        
        # Start
        return self.start_process(name)

    def check_process_health(self, name: str) -> str:
        """
        Check health of a specific process.
        Returns: 'running', 'stopped', 'failed', 'zombie'
        """
        if name not in self.processes:
            return 'unknown'
        
        proc_info = self.processes[name]
        
        if name not in self.process_handles:
            return 'stopped'
        
        handle = self.process_handles[name]
        
        # Check if process is running
        poll_result = handle.poll()
        
        if poll_result is None:
            # Process is running
            return 'running'
        elif poll_result == 0:
            # Process exited normally
            return 'stopped'
        else:
            # Process crashed
            proc_info.status = 'failed'
            proc_info.error = f"Exit code: {poll_result}"
            return 'failed'

    def check_system_health(self) -> Dict:
        """Check overall system health."""
        health = {
            'timestamp': datetime.now().isoformat(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent if sys.platform != 'win32' else psutil.disk_usage('C:').percent,
            'processes': {},
            'alerts': []
        }
        
        # Check each process
        for name in self.processes:
            status = self.check_process_health(name)
            health['processes'][name] = status
            
            # Auto-restart failed processes
            if status == 'failed' and self.daemon:
                logger.warning(f"Process {name} failed, attempting restart...")
                self.restart_process(name)
        
        # Check system thresholds
        if health['cpu_percent'] > self.cpu_threshold:
            alert = f"High CPU usage: {health['cpu_percent']}%"
            health['alerts'].append(alert)
            self.send_alert('warning', alert)
        
        if health['memory_percent'] > self.memory_threshold:
            alert = f"High memory usage: {health['memory_percent']}%"
            health['alerts'].append(alert)
            self.send_alert('warning', alert)
        
        if health['disk_percent'] > self.disk_threshold:
            alert = f"High disk usage: {health['disk_percent']}%"
            health['alerts'].append(alert)
            self.send_alert('critical', alert)
        
        return health

    def send_alert(self, level: str, message: str):
        """Send an alert notification."""
        alert = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'message': message
        }
        
        self.alerts.append(alert)
        
        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
        
        logger.warning(f"[{level.upper()}] {message}")
        
        # In production, this could send email/SMS/Slack notification
        self._log_health_event('alert', alert)

    def _log_health_event(self, event_type: str, data: Dict):
        """Log health event to file."""
        try:
            self.health_log_path.parent.mkdir(parents=True, exist_ok=True)
            
            event = {
                'timestamp': datetime.now().isoformat(),
                'type': event_type,
                'data': data
            }
            
            # Append to health log
            with open(self.health_log_path, 'a', encoding='utf-8') as f:
                f.write(f"{json.dumps(event)}\n")
                
        except Exception as e:
            logger.error(f"Failed to log health event: {e}")

    def generate_health_report(self) -> str:
        """Generate a health report."""
        health = self.check_system_health()
        
        report = f"""# AI Employee Health Report

Generated: {health['timestamp']}

## System Resources

| Resource | Usage | Status |
|----------|-------|--------|
| CPU | {health['cpu_percent']:.1f}% | {'⚠️ High' if health['cpu_percent'] > self.cpu_threshold else '✅ OK'} |
| Memory | {health['memory_percent']:.1f}% | {'⚠️ High' if health['memory_percent'] > self.memory_threshold else '✅ OK'} |
| Disk | {health['disk_percent']:.1f}% | {'⚠️ High' if health['disk_percent'] > self.disk_threshold else '✅ OK'} |

## Process Status

| Process | Status | Restarts | Last Restart |
|---------|--------|----------|--------------|
"""
        
        for name, status in health['processes'].items():
            proc_info = self.processes.get(name)
            restarts = proc_info.restart_count if proc_info else 0
            last_restart = proc_info.last_restart.strftime('%Y-%m-%d %H:%M') if proc_info and proc_info.last_restart else '-'
            
            status_icon = {'running': '✅', 'stopped': '⏸️', 'failed': '❌', 'unknown': '❓'}.get(status, '❓')
            report += f"| {name} | {status_icon} {status} | {restarts} | {last_restart} |\n"
        
        if self.alerts:
            report += f"\n## Recent Alerts ({len(self.alerts)})\n\n"
            for alert in self.alerts[-10:]:
                icon = {'critical': '🔴', 'warning': '⚠️', 'info': 'ℹ️'}.get(alert['level'], '•')
                report += f"- {icon} [{alert['timestamp']}] {alert['message']}\n"
        
        return report

    def run_cycle(self):
        """Run one monitoring cycle."""
        logger.debug("Running health check cycle...")
        
        # Check system health
        health = self.check_system_health()
        
        # Start any stopped processes
        for name, status in health['processes'].items():
            if status == 'stopped' and self.daemon:
                logger.info(f"Starting stopped process: {name}")
                self.start_process(name)
        
        # Update health report
        report = self.generate_health_report()
        report_file = self.vault_path / 'Health_Report.md'
        report_file.write_text(report, encoding='utf-8')
        
        logger.debug("Health check complete")

    def run(self):
        """Main watchdog loop."""
        logger.info("Starting Watchdog...")
        
        # Handle shutdown signals
        def signal_handler(sig, frame):
            logger.info("Shutdown signal received")
            self.running = False
            
            # Stop all processes
            logger.info("Stopping all monitored processes...")
            for name in list(self.process_handles.keys()):
                self.stop_process(name)
            
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start all registered processes
        if self.daemon:
            logger.info("Starting all monitored processes...")
            for name in self.processes:
                self.start_process(name)
        
        # Main monitoring loop
        while self.running:
            try:
                self.run_cycle()
            except Exception as e:
                logger.error(f"Error in health check cycle: {e}")
            
            if self.daemon:
                time.sleep(self.check_interval)
            else:
                break
        
        logger.info("Watchdog stopped")


def main():
    """Main entry point."""
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description='AI Employee Watchdog')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--daemon', action='store_true', help='Run in daemon mode')
    parser.add_argument('--once', action='store_true', help='Run single check and exit')
    parser.add_argument('--report', action='store_true', help='Generate health report')
    parser.add_argument('--start', help='Start a specific process')
    parser.add_argument('--stop', help='Stop a specific process')
    parser.add_argument('--status', action='store_true', help='Show process status')
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create watchdog
    daemon = args.daemon or not args.once
    watchdog = Watchdog(str(vault_path), daemon=daemon)

    # Handle commands
    if args.report:
        report = watchdog.generate_health_report()
        # Use UTF-8 encoding for Windows console
        try:
            print(report.encode('utf-8', errors='ignore').decode('utf-8'))
        except:
            # Fallback: print without unicode
            print(report.encode('ascii', errors='ignore').decode('ascii'))
        return

    if args.status:
        health = watchdog.check_system_health()
        print("\nProcess Status:")
        for name, status in health['processes'].items():
            # Use ASCII-safe icons
            icon = {'running': '[OK]', 'stopped': '[--]', 'failed': '[!!]'}.get(status, '[??]')
            print(f"  {icon} {name}: {status}")
        return
    
    if args.start:
        success = watchdog.start_process(args.start)
        sys.exit(0 if success else 1)
    
    if args.stop:
        success = watchdog.stop_process(args.stop)
        sys.exit(0 if success else 1)
    
    # Run
    watchdog.run()


if __name__ == '__main__':
    main()
