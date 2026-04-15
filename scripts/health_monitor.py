"""
Health Monitor - Platinum Tier

Monitors AI Employee system health on cloud VM.
Checks watchers, disk space, memory, and services.

Usage:
    python health_monitor.py Vault --check
    python health_monitor.py Vault --report
"""

import sys
import json
import logging
import psutil
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('HealthMonitor')


class HealthMonitor:
    """Monitor AI Employee system health."""

    def __init__(self, vault_path: str):
        """
        Initialize health monitor.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_dir = self.vault_path / 'Logs'
        self.health_dir = self.logs_dir / 'Health'
        self.health_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Health Monitor initialized for: {vault_path}")

    def check_system_health(self) -> Dict[str, Any]:
        """
        Check overall system health.
        
        Returns:
            Health report dictionary
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'system': self._check_system_resources(),
            'services': self._check_services(),
            'vault': self._check_vault_health(),
            'status': 'healthy',
            'alerts': []
        }
        
        # Determine overall status
        if report['system']['cpu_percent'] > 90:
            report['status'] = 'critical'
            report['alerts'].append('CPU usage > 90%')
        
        if report['system']['memory_percent'] > 90:
            report['status'] = 'critical'
            report['alerts'].append('Memory usage > 90%')
        
        if report['system']['disk_percent'] > 90:
            report['status'] = 'warning'
            report['alerts'].append('Disk usage > 90%')
        
        if not report['services']['watchers_running']:
            report['status'] = 'warning'
            report['alerts'].append('No watchersers running')
        
        # Save report
        self._save_report(report)
        
        return report

    def _check_system_resources(self) -> Dict[str, Any]:
        """Check CPU, memory, disk usage."""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'memory_available_mb': psutil.virtual_memory().available / (1024 * 1024),
            'disk_percent': shutil.disk_usage(str(self.vault_path)).percent,
            'disk_free_gb': shutil.disk_usage(str(self.vault_path)).free / (1024 * 1024 * 1024),
            'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            'uptime_hours': (datetime.now() - datetime.fromtimestamp(psutil.boot_time())).total_seconds() / 3600
        }

    def _check_services(self) -> Dict[str, Any]:
        """Check if watchers are running."""
        watchers = [
            'gmail_watcher.py',
            'filesystem_watcher.py',
            'cloud_draft_agent.py',
            'orchestrator.py'
        ]
        
        running_watchers = 0
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = ' '.join(proc.info['cmdline'] or [])
                for watcher in watchers:
                    if watcher in cmdline:
                        running_watchers += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return {
            'watchers_running': running_watchers,
            'expected_watchers': len(watchers),
            'status': 'healthy' if running_watchers > 0 else 'unhealthy'
        }

    def _check_vault_health(self) -> Dict[str, Any]:
        """Check vault folder health."""
        folders = {
            'Needs_Action': 0,
            'Drafts': 0,
            'Approved': 0,
            'Done': 0,
            'Pending_Approval': 0
        }
        
        for folder in folders.keys():
            folder_path = self.vault_path / folder
            if folder_path.exists():
                folders[folder] = len(list(folder_path.glob('*.md')))
        
        # Check for stale items (older than 7 days)
        stale_items = 0
        for folder in ['Needs_Action', 'Drafts', 'Approved']:
            folder_path = self.vault_path / folder
            if folder_path.exists():
                for file in folder_path.glob('*.md'):
                    age = datetime.now() - datetime.fromtimestamp(file.stat().st_mtime)
                    if age > timedelta(days=7):
                        stale_items += 1
        
        return {
            'folder_counts': folders,
            'stale_items': stale_items,
            'total_items': sum(folders.values()),
            'status': 'warning' if stale_items > 10 else 'healthy'
        }

    def _save_report(self, report: Dict) -> None:
        """Save health report to file."""
        date_str = datetime.now().strftime('%Y-%m-%d')
        report_file = self.health_dir / f'{date_str}_health.jsonl'
        
        with open(report_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(report) + '\n')

    def generate_report(self, days: int = 7) -> str:
        """
        Generate health report summary.
        
        Args:
            days: Number of days to summarize
            
        Returns:
            Report text
        """
        reports = []
        
        # Read reports from last N days
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            report_file = self.health_dir / f'{date_str}_health.jsonl'
            
            if report_file.exists():
                with open(report_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            reports.append(json.loads(line.strip()))
                        except:
                            pass
        
        # Generate summary
        summary = f"""# Health Report - Last {days} Days

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## System Resources
- **Average CPU:** {self._avg(reports, 'system.cpu_percent'):.1f}%
- **Average Memory:** {self._avg(reports, 'system.memory_percent'):.1f}%
- **Disk Free:** {self._latest(reports, 'system.disk_free_gb'):.1f} GB

## Services
- **Watchers Running:** {self._latest(reports, 'services.watchers_running')}
- **Expected Watchers:** {self._latest(reports, 'services.expected_watchers')}

## Vault Health
- **Total Items:** {self._latest(reports, 'vault.total_items')}
- **Stale Items:** {self._latest(reports, 'vault.stale_items')}

## Alerts
{self._format_alerts(reports)}

## Status History
{self._format_status_history(reports)}
"""
        
        return summary

    def _avg(self, reports: List[Dict], path: str) -> float:
        """Get average value from reports."""
        values = [self._get_nested(r, path) for r in reports if self._get_nested(r, path) is not None]
        return sum(values) / len(values) if values else 0

    def _latest(self, reports: List[Dict], path: str) -> Any:
        """Get latest value from reports."""
        for r in reversed(reports):
            val = self._get_nested(r, path)
            if val is not None:
                return val
        return 0

    def _get_nested(self, d: Dict, path: str) -> Any:
        """Get nested dictionary value."""
        keys = path.split('.')
        val = d
        for key in keys:
            if isinstance(val, dict):
                val = val.get(key)
            else:
                return None
        return val

    def _format_alerts(self, reports: List[Dict]) -> str:
        """Format alerts section."""
        alerts = []
        for r in reports:
            alerts.extend(r.get('alerts', []))
        
        if not alerts:
            return "No alerts in period"
        
        # Count unique alerts
        alert_counts = {}
        for alert in alerts:
            alert_counts[alert] = alert_counts.get(alert, 0) + 1
        
        lines = []
        for alert, count in sorted(alert_counts.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- {alert} ({count} times)")
        
        return "\n".join(lines)

    def _format_status_history(self, reports: List[Dict]) -> str:
        """Format status history."""
        if not reports:
            return "No data"
        
        # Group by status
        status_counts = {}
        for r in reports:
            status = r.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        lines = []
        for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
            icon = '✅' if status == 'healthy' else '⚠️' if status == 'warning' else '❌'
            lines.append(f"- {icon} {status}: {count} checks")
        
        return "\n".join(lines)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Health Monitor - Platinum Tier")
        print()
        print("Usage: python health_monitor.py <vault_path> [options]")
        print()
        print("Options:")
        print("  --check       Run health check")
        print("  --report      Generate report summary")
        print("  --days N      Report days (default: 7)")
        sys.exit(1)

    vault_path = sys.argv[1]
    
    # Parse options
    check = False
    report = False
    days = 7
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--check':
            check = True
            i += 1
        elif sys.argv[i] == '--report':
            report = True
            i += 1
        elif sys.argv[i] == '--days' and i + 1 < len(sys.argv):
            days = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1

    try:
        monitor = HealthMonitor(vault_path)
        
        if check:
            health = monitor.check_system_health()
            print(f"\n{'='*60}")
            print(f"Health Check: {health['status'].upper()}")
            print(f"{'='*60}")
            print(f"CPU: {health['system']['cpu_percent']:.1f}%")
            print(f"Memory: {health['system']['memory_percent']:.1f}%")
            print(f"Disk: {health['system']['disk_percent']:.1f}%")
            print(f"Watchers: {health['services']['watchers_running']}")
            if health['alerts']:
                print(f"\nAlerts:")
                for alert in health['alerts']:
                    print(f"  ⚠️  {alert}")
        
        if report:
            report_text = monitor.generate_report(days=days)
            print(report_text)
        
    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
