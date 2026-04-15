"""
Scheduler Module

Manages scheduled tasks via cron (Unix) or Task Scheduler (Windows).
Automates daily briefings, weekly audits, and recurring task processing.

Usage:
    python scheduler.py install [--platform windows|unix]
    python scheduler.py list
    python scheduler.py uninstall
"""

import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


# Task definitions
TASKS = {
    'daily-briefing': {
        'name': 'AI Employee Daily Briefing',
        'description': 'Generate morning briefing at 8 AM',
        'schedule': '0 8 * * *',  # Daily at 8 AM
        'command': 'python scripts/orchestrator.py {vault} --task daily-briefing'
    },
    'task-processing': {
        'name': 'AI Employee Task Processing',
        'description': 'Process Needs_Action items every 5 minutes',
        'schedule': '*/5 * * * *',  # Every 5 minutes
        'command': 'python scripts/orchestrator.py {vault}'
    },
    'weekly-audit': {
        'name': 'AI Employee Weekly Audit',
        'description': 'Weekly business audit on Sunday at 10 PM',
        'schedule': '0 22 * * 0',  # Sunday at 10 PM
        'command': 'python scripts/orchestrator.py {vault} --task weekly-audit'
    },
    'dashboard-update': {
        'name': 'AI Employee Dashboard Update',
        'description': 'Update Dashboard.md every 15 minutes',
        'schedule': '*/15 * * * *',  # Every 15 minutes
        'command': 'python scripts/orchestrator.py {vault} --task update-dashboard'
    }
}


class Scheduler:
    """Manages scheduled tasks."""
    
    def __init__(self, vault_path: str):
        """
        Initialize scheduler.
        
        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path).resolve()
        self.scripts_dir = Path(__file__).parent
        self.logs_dir = self.vault_path / 'Logs'
        
        # Ensure logs directory exists
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('Scheduler')
        self._setup_logging()
        
        # Detect platform
        self.platform = 'windows' if sys.platform == 'win32' else 'unix'
    
    def _setup_logging(self) -> None:
        """Set up logging."""
        log_file = self.logs_dir / 'scheduler.log'
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def install(self, platform: Optional[str] = None, task: Optional[str] = None) -> bool:
        """
        Install scheduled tasks.
        
        Args:
            platform: Force platform (windows/unix), auto-detect if None
            task: Install specific task only, all if None
            
        Returns:
            True if successful
        """
        plat = platform or self.platform
        
        self.logger.info(f"Installing tasks for {plat}...")
        
        tasks_to_install = {k: v for k, v in TASKS.items()}
        if task:
            if task not in tasks_to_install:
                self.logger.error(f"Unknown task: {task}")
                return False
            tasks_to_install = {task: tasks_to_install[task]}
        
        if plat == 'windows':
            return self._install_windows(tasks_to_install)
        else:
            return self._install_unix(tasks_to_install)
    
    def _install_windows(self, tasks: Dict) -> bool:
        """Install tasks using Windows Task Scheduler."""
        success = True
        
        for task_id, config in tasks.items():
            task_name = f"AI Employee - {config['name']}"
            command = config['command'].replace('{vault}', str(self.vault_path))
            
            # Build schtasks command
            cmd = [
                'schtasks', '/Create',
                '/TN', task_name,
                '/TR', f'cmd /c "cd /d {self.scripts_dir} && {command}"',
                '/SC', 'DAILY',  # Will be overridden by cron expression
                '/ST', '08:00',  # Default time
                '/RL', 'HIGHEST',
                '/F'
            ]
            
            # Parse cron to get time
            cron = config['schedule'].split()
            if len(cron) >= 2:
                minute = cron[0]
                hour = cron[1]
                if minute != '*' and hour != '*':
                    cmd[7] = f'{hour.zfill(2)}:{minute.zfill(2)}'
                elif hour != '*':
                    cmd[7] = f'{hour.zfill(2)}:00'
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.info(f"Installed: {task_name}")
                else:
                    self.logger.error(f"Failed: {task_name} - {result.stderr}")
                    success = False
            except Exception as e:
                self.logger.error(f"Error installing {task_name}: {e}")
                success = False
        
        return success
    
    def _install_unix(self, tasks: Dict) -> bool:
        """Install tasks using cron."""
        # Get current crontab
        try:
            result = subprocess.run(
                ['crontab', '-l'],
                capture_output=True,
                text=True
            )
            current_crontab = result.stdout if result.returncode == 0 else ''
        except Exception:
            current_crontab = ''
        
        # Remove existing AI Employee entries
        lines = current_crontab.split('\n')
        new_lines = [l for l in lines if 'AI Employee' not in l and 
                     'orchestrator.py' not in l]
        
        # Add new entries
        for task_id, config in tasks.items():
            command = config['command'].replace('{vault}', str(self.vault_path))
            full_command = f"cd {self.scripts_dir} && {command}"
            
            # Add comment
            new_lines.append(f"# AI Employee - {config['name']}")
            new_lines.append(f"{config['schedule']} {full_command}")
            new_lines.append("")
        
        # Install new crontab
        crontab_content = '\n'.join(new_lines)
        
        try:
            proc = subprocess.Popen(
                ['crontab', '-'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = proc.communicate(crontab_content)
            
            if proc.returncode == 0:
                self.logger.info(f"Installed {len(tasks)} cron entries")
                return True
            else:
                self.logger.error(f"Crontab install failed: {stderr}")
                return False
        except Exception as e:
            self.logger.error(f"Error installing crontab: {e}")
            return False
    
    def uninstall(self, platform: Optional[str] = None) -> bool:
        """
        Remove scheduled tasks.
        
        Args:
            platform: Force platform (windows/unix), auto-detect if None
            
        Returns:
            True if successful
        """
        plat = platform or self.platform
        
        self.logger.info(f"Removing tasks for {plat}...")
        
        if plat == 'windows':
            return self._uninstall_windows()
        else:
            return self._uninstall_unix()
    
    def _uninstall_windows(self) -> bool:
        """Remove Windows scheduled tasks."""
        success = True
        
        for task_id, config in TASKS.items():
            task_name = f"AI Employee - {config['name']}"
            
            cmd = ['schtasks', '/Delete', '/TN', task_name, '/F']
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.info(f"Removed: {task_name}")
                else:
                    self.logger.debug(f"Not found: {task_name}")
            except Exception as e:
                self.logger.debug(f"Error removing {task_name}: {e}")
        
        return success
    
    def _uninstall_unix(self) -> bool:
        """Remove cron entries."""
        # Get current crontab
        try:
            result = subprocess.run(
                ['crontab', '-l'],
                capture_output=True,
                text=True
            )
            current_crontab = result.stdout if result.returncode == 0 else ''
        except Exception:
            return True
        
        # Remove AI Employee entries
        lines = current_crontab.split('\n')
        new_lines = []
        skip_next = False
        
        for line in lines:
            if skip_next:
                skip_next = False
                continue
            if 'AI Employee' in line or 'orchestrator.py' in line:
                continue
            # Skip empty lines after comments
            if line.startswith('#') and 'AI Employee' in line:
                skip_next = True
                continue
            new_lines.append(line)
        
        # Install cleaned crontab
        crontab_content = '\n'.join(new_lines).strip()
        
        try:
            if crontab_content:
                proc = subprocess.Popen(
                    ['crontab', '-'],
                    stdin=subprocess.PIPE,
                    text=True
                )
                proc.communicate(crontab_content)
            else:
                subprocess.run(['crontab', '-r'], check=False)
            
            self.logger.info("Removed all AI Employee cron entries")
            return True
        except Exception as e:
            self.logger.error(f"Error removing crontab: {e}")
            return False
    
    def list_tasks(self) -> List[Dict]:
        """List all configured tasks."""
        return [
            {
                'id': task_id,
                'name': config['name'],
                'description': config['description'],
                'schedule': config['schedule'],
                'command': config['command'].replace('{vault}', str(self.vault_path))
            }
            for task_id, config in TASKS.items()
        ]
    
    def run_task(self, task_id: str) -> bool:
        """
        Run a task manually.
        
        Args:
            task_id: Task identifier
            
        Returns:
            True if successful
        """
        if task_id not in TASKS:
            self.logger.error(f"Unknown task: {task_id}")
            return False
        
        config = TASKS[task_id]
        command = config['command'].replace('{vault}', str(self.vault_path))
        
        self.logger.info(f"Running task: {config['name']}")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=str(self.scripts_dir),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Task completed: {task_id}")
                return True
            else:
                self.logger.error(f"Task failed: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"Error running task: {e}")
            return False


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='AI Employee Scheduler - Manage scheduled tasks'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        'command',
        choices=['install', 'uninstall', 'list', 'run'],
        help='Command to run'
    )
    parser.add_argument(
        '--task',
        help='Specific task (for install/run)'
    )
    parser.add_argument(
        '--platform',
        choices=['windows', 'unix'],
        help='Force platform (auto-detect if not specified)'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    scheduler = Scheduler(str(vault_path))
    
    if args.command == 'install':
        success = scheduler.install(platform=args.platform, task=args.task)
        print(f"Install {'successful' if success else 'failed'}")
        sys.exit(0 if success else 1)
        
    elif args.command == 'uninstall':
        success = scheduler.uninstall(platform=args.platform)
        print(f"Uninstall {'successful' if success else 'failed'}")
        sys.exit(0 if success else 1)
        
    elif args.command == 'list':
        tasks = scheduler.list_tasks()
        print(f"\nConfigured Tasks ({len(tasks)}):\n")
        for task in tasks:
            print(f"  ID: {task['id']}")
            print(f"  Name: {task['name']}")
            print(f"  Description: {task['description']}")
            print(f"  Schedule: {task['schedule']}")
            print(f"  Command: {task['command']}")
            print()
            
    elif args.command == 'run':
        if not args.task:
            print("Error: --task required for run command")
            sys.exit(1)
        success = scheduler.run_task(args.task)
        print(f"Task {'completed' if success else 'failed'}")
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
