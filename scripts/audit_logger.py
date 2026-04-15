"""
Audit Logger - Gold Tier

Comprehensive audit logging system for the AI Employee.
Logs all actions, decisions, and state changes for compliance and debugging.

Features:
- Structured JSON logging
- Action categorization
- Performance metrics
- Compliance reports
- Log rotation

Usage:
    python audit_logger.py Vault log_action --action "email_sent" --details '{"to": "test@example.com"}'
    python audit_logger.py Vault get_report --days 7
    python audit_logger.py Vault get_metrics
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from collections import defaultdict
import hashlib


class AuditLogger:
    """Comprehensive audit logging for AI Employee."""

    def __init__(self, vault_path: str):
        """
        Initialize audit logger.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.logs_dir = self.vault_path / 'Logs'
        self.audit_dir = self.logs_dir / 'Audit'
        
        # Ensure directories exist
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('AuditLogger')
        self.logger.setLevel(logging.INFO)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        self.logger.addHandler(ch)

    def log_action(self, action_type: str, details: Dict[str, Any], 
                   status: str = 'success', actor: str = 'ai_employee') -> str:
        """
        Log an action to the audit trail.
        
        Args:
            action_type: Type of action (e.g., 'email_sent', 'payment_made', 'post_created')
            details: Action details as dictionary
            status: Action status (success, failed, pending)
            actor: Who/what performed the action
            
        Returns:
            Log entry ID
        """
        timestamp = datetime.now()
        date_str = timestamp.strftime('%Y-%m-%d')
        
        # Create log entry
        entry = {
            'id': self._generate_entry_id(timestamp, action_type),
            'timestamp': timestamp.isoformat(),
            'date': date_str,
            'action_type': action_type,
            'status': status,
            'actor': actor,
            'details': details,
            'metadata': {
                'vault_path': str(self.vault_path),
                'version': '1.0.0'
            }
        }
        
        # Append to daily log file
        log_file = self.audit_dir / f'{date_str}_audit.jsonl'
        self._append_to_log(log_file, entry)
        
        # Update master index
        self._update_index(entry)
        
        self.logger.info(f"Audit logged: {action_type} ({status}) - ID: {entry['id']}")
        
        return entry['id']

    def log_decision(self, decision_type: str, context: Dict[str, Any],
                    decision: str, reasoning: str, alternatives: List[str] = None) -> str:
        """
        Log a decision made by the AI Employee.
        
        Args:
            decision_type: Type of decision
            context: Decision context
            decision: The decision made
            reasoning: Reasoning behind the decision
            alternatives: Alternative options considered
            
        Returns:
            Log entry ID
        """
        return self.log_action(
            action_type=f'decision_{decision_type}',
            details={
                'context': context,
                'decision': decision,
                'reasoning': reasoning,
                'alternatives': alternatives or []
            },
            status='completed'
        )

    def log_error(self, error_type: str, error_message: str, 
                  context: Dict[str, Any], stack_trace: str = None) -> str:
        """
        Log an error or exception.
        
        Args:
            error_type: Type of error
            error_message: Error message
            context: Error context
            stack_trace: Optional stack trace
            
        Returns:
            Log entry ID
        """
        return self.log_action(
            action_type=f'error_{error_type}',
            details={
                'message': error_message,
                'context': context,
                'stack_trace': stack_trace
            },
            status='failed'
        )

    def log_state_change(self, entity_type: str, entity_id: str,
                        old_state: Dict[str, Any], new_state: Dict[str, Any]) -> str:
        """
        Log a state change for an entity.
        
        Args:
            entity_type: Type of entity (e.g., 'task', 'approval', 'invoice')
            entity_id: Entity identifier
            old_state: Previous state
            new_state: New state
            
        Returns:
            Log entry ID
        """
        return self.log_action(
            action_type='state_change',
            details={
                'entity_type': entity_type,
                'entity_id': entity_id,
                'old_state': old_state,
                'new_state': new_state,
                'changes': self._calculate_changes(old_state, new_state)
            },
            status='completed'
        )

    def get_report(self, days: int = 7, action_type: str = None) -> Dict[str, Any]:
        """
        Generate audit report for a period.
        
        Args:
            days: Number of days to report on
            action_type: Filter by action type (optional)
            
        Returns:
            Audit report dictionary
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        entries = []
        
        # Read all log files in period
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            log_file = self.audit_dir / f'{date_str}_audit.jsonl'
            
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            entry = json.loads(line.strip())
                            if action_type is None or entry['action_type'] == action_type:
                                entries.append(entry)
                        except:
                            pass
            
            current_date += timedelta(days=1)
        
        # Generate statistics
        stats = self._calculate_statistics(entries)
        
        return {
            'period': {
                'start': start_date.strftime('%Y-%m-%d'),
                'end': end_date.strftime('%Y-%m-%d'),
                'days': days
            },
            'total_entries': len(entries),
            'statistics': stats,
            'entries': entries[:100]  # Limit to first 100 for readability
        }

    def get_metrics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get performance metrics.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Metrics dictionary
        """
        report = self.get_report(days=days)
        entries = report['entries']
        
        # Calculate metrics
        action_counts = defaultdict(int)
        error_counts = defaultdict(int)
        success_rate = 0
        
        for entry in entries:
            if entry['status'] == 'success':
                action_counts[entry['action_type']] += 1
            elif entry['status'] == 'failed':
                error_counts[entry['action_type']] += 1
        
        total_actions = sum(action_counts.values())
        total_errors = sum(error_counts.values())
        
        if total_actions + total_errors > 0:
            success_rate = (total_actions / (total_actions + total_errors)) * 100
        
        return {
            'period': f"Last {days} days",
            'total_actions': total_actions,
            'total_errors': total_errors,
            'success_rate': f"{success_rate:.2f}%",
            'actions_by_type': dict(action_counts),
            'errors_by_type': dict(error_counts),
            'top_actions': sorted(action_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            'recommendations': self._generate_recommendations(action_counts, error_counts)
        }

    def _generate_entry_id(self, timestamp: datetime, action_type: str) -> str:
        """Generate unique entry ID."""
        data = f"{timestamp.isoformat()}-{action_type}"
        return hashlib.md5(data.encode()).hexdigest()[:12]

    def _append_to_log(self, log_file: Path, entry: Dict) -> None:
        """Append entry to JSONL log file."""
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

    def _update_index(self, entry: Dict) -> None:
        """Update master index file."""
        index_file = self.audit_dir / 'index.json'
        
        index = {'entries': [], 'last_updated': datetime.now().isoformat()}
        
        if index_file.exists():
            try:
                with open(index_file, 'r', encoding='utf-8') as f:
                    index = json.load(f)
            except:
                pass
        
        index['entries'].append({
            'id': entry['id'],
            'timestamp': entry['timestamp'],
            'action_type': entry['action_type'],
            'status': entry['status']
        })
        
        # Keep only last 1000 entries in index
        index['entries'] = index['entries'][-1000:]
        
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2)

    def _calculate_changes(self, old_state: Dict, new_state: Dict) -> Dict[str, Any]:
        """Calculate state changes."""
        changes = {}
        all_keys = set(old_state.keys()) | set(new_state.keys())
        
        for key in all_keys:
            old_val = old_state.get(key)
            new_val = new_state.get(key)
            
            if old_val != new_val:
                changes[key] = {
                    'from': old_val,
                    'to': new_val
                }
        
        return changes

    def _calculate_statistics(self, entries: List[Dict]) -> Dict[str, Any]:
        """Calculate statistics from entries."""
        stats = {
            'total': len(entries),
            'by_status': defaultdict(int),
            'by_type': defaultdict(int),
            'by_actor': defaultdict(int),
            'timeline': []
        }
        
        for entry in entries:
            stats['by_status'][entry['status']] += 1
            stats['by_type'][entry['action_type']] += 1
            stats['by_actor'][entry.get('actor', 'unknown')] += 1
        
        # Convert defaultdicts to regular dicts
        stats['by_status'] = dict(stats['by_status'])
        stats['by_type'] = dict(stats['by_type'])
        stats['by_actor'] = dict(stats['by_actor'])
        
        return stats

    def _generate_recommendations(self, actions: Dict, errors: Dict) -> List[str]:
        """Generate recommendations based on metrics."""
        recommendations = []
        
        # Check error rates
        for action_type, error_count in errors.items():
            action_count = actions.get(action_type, 0)
            total = action_count + error_count
            
            if total > 0 and (error_count / total) > 0.2:
                recommendations.append(
                    f"High error rate ({error_count}/{total}) for {action_type} - investigate root cause"
                )
        
        # Check for low activity
        total_actions = sum(actions.values())
        if total_actions < 10:
            recommendations.append("Low activity detected - ensure watchers are running")
        
        if not recommendations:
            recommendations.append("System operating normally - no issues detected")
        
        return recommendations


def main():
    """Main entry point."""
    if len(sys.argv) < 3:
        print("Audit Logger - Gold Tier")
        print()
        print("Usage: python audit_logger.py <vault_path> <command> [options]")
        print()
        print("Commands:")
        print("  log_action --action <type> --details '<json>' [--status <status>]")
        print("  log_decision --type <type> --decision <text> --reasoning <text>")
        print("  log_error --type <type> --message <text> --context '<json>'")
        print("  get_report [--days N] [--action-type <type>]")
        print("  get_metrics [--days N]")
        print()
        print("Examples:")
        print('  python audit_logger.py Vault log_action --action email_sent --details \'{"to": "test@example.com"}\'')
        print("  python audit_logger.py Vault get_report --days 7")
        print("  python audit_logger.py Vault get_metrics")
        sys.exit(1)

    vault_path = sys.argv[1]
    command = sys.argv[2]

    # Parse options
    kwargs = {}
    i = 3
    while i < len(sys.argv):
        if sys.argv[i].startswith('--'):
            key = sys.argv[i].replace('--', '')
            if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--'):
                value = sys.argv[i + 1]
                # Try to parse as JSON
                if value.startswith('{') and value.endswith('}'):
                    try:
                        value = json.loads(value)
                    except:
                        pass
                kwargs[key] = value
                i += 2
            else:
                kwargs[key] = True
                i += 1
        else:
            i += 1

    try:
        logger = AuditLogger(vault_path)

        if command == 'log_action':
            entry_id = logger.log_action(
                action_type=kwargs.get('action', 'unknown'),
                details=kwargs.get('details', {}),
                status=kwargs.get('status', 'success')
            )
            print(f"[OK] Action logged: {entry_id}")

        elif command == 'log_decision':
            entry_id = logger.log_decision(
                decision_type=kwargs.get('type', 'general'),
                context=kwargs.get('context', {}),
                decision=kwargs.get('decision', ''),
                reasoning=kwargs.get('reasoning', ''),
                alternatives=kwargs.get('alternatives', [])
            )
            print(f"[OK] Decision logged: {entry_id}")

        elif command == 'log_error':
            entry_id = logger.log_error(
                error_type=kwargs.get('type', 'general'),
                error_message=kwargs.get('message', ''),
                context=kwargs.get('context', {})
            )
            print(f"[OK] Error logged: {entry_id}")

        elif command == 'get_report':
            days = int(kwargs.get('days', 7))
            report = logger.get_report(days=days, action_type=kwargs.get('action_type'))
            print(f"[OK] Audit Report (Last {days} days)")
            print(f"Total Entries: {report['total_entries']}")
            print(f"Statistics: {json.dumps(report['statistics'], indent=2)}")

        elif command == 'get_metrics':
            days = int(kwargs.get('days', 30))
            metrics = logger.get_metrics(days=days)
            print(f"[OK] Performance Metrics")
            print(json.dumps(metrics, indent=2))

        else:
            print(f"[ERROR] Unknown command: {command}")
            sys.exit(1)

    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
