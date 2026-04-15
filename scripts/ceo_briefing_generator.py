"""
CEO Briefing Generator - Gold Tier

Generates comprehensive weekly business briefings including:
- Financial summary from Odoo
- Task completion analysis
- Social media performance
- Bottleneck identification
- Proactive suggestions

Usage:
    python ceo_briefing_generator.py Vault --days 7
    python ceo_briefing_generator.py Vault --generate-briefing
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import re

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass


class CEOBriefingGenerator:
    """Generates Monday Morning CEO Briefings."""

    def __init__(self, vault_path: str):
        """
        Initialize briefing generator.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.briefings_dir = self.vault_path / 'Briefings'
        self.done_dir = self.vault_path / 'Done'
        self.logs_dir = self.vault_path / 'Logs'
        self.accounting_dir = self.vault_path / 'Accounting'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.company_handbook = self.vault_path / 'Company_Handbook.md'
        
        # Ensure directories exist
        self.briefings_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('CEOBriefing')
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(levelname)s - %(message)s'))
        self.logger.addHandler(handler)

    def generate_briefing(self, days: int = 7, include_odoo: bool = True) -> str:
        """
        Generate comprehensive CEO briefing.
        
        Args:
            days: Number of days to cover (default 7 for weekly)
            include_odoo: Whether to include Odoo financial data
            
        Returns:
            Generated briefing content
        """
        period_end = datetime.now()
        period_start = period_end - timedelta(days=days)
        
        # Gather data
        tasks_data = self._analyze_tasks(period_start, period_end)
        financial_data = self._get_financial_summary(include_odoo)
        social_data = self._get_social_summary()
        bottlenecks = self._identify_bottlenecks(tasks_data)
        suggestions = self._generate_suggestions(tasks_data, financial_data, bottlenecks)
        
        # Generate briefing
        briefing_date = period_end.strftime('%Y-%m-%d')
        day_name = period_end.strftime('%A')
        
        briefing = f"""---
generated: {datetime.now().isoformat()}
period: {period_start.strftime('%Y-%m-%d')} to {period_end.strftime('%Y-%m-%d')}
days: {days}
type: ceo_briefing
---

# {day_name} Morning CEO Briefing

> **Period:** {period_start.strftime('%B %d')} - {period_end.strftime('%B %d, %Y')}  
> **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 📊 Executive Summary

{self._generate_executive_summary(tasks_data, financial_data, bottlenecks)}

---

## 💰 Financial Performance

### Revenue Summary
| Metric | Amount | Status |
|--------|--------|--------|
| **Total Revenue** | ${financial_data['revenue']:,.2f} | {self._get_status_icon(financial_data['revenue'], financial_data.get('target', 0))} |
| **Total Expenses** | ${financial_data['expenses']:,.2f} | - |
| **Net Profit** | ${financial_data['net_profit']:,.2f} | {self._get_status_icon(financial_data['net_profit'], 0)} |
| **Outstanding Invoices** | ${financial_data.get('outstanding', 0):,.2f} | ⏳ |

### Revenue Trend
{self._generate_revenue_trend(financial_data)}

---

## ✅ Task Completion Analysis

### Overview
| Metric | Count | Rate |
|--------|-------|------|
| **Tasks Completed** | {tasks_data['completed']} | {tasks_data['completion_rate']:.1f}% |
| **Tasks Pending** | {tasks_data['pending']} | - |
| **Tasks Rejected** | {tasks_data['rejected']} | - |

### Completed by Category
{self._format_task_categories(tasks_data.get('categories', {}))}

---

## 📈 Social Media Performance

### Activity Summary
| Platform | Posts | Status |
|----------|-------|--------|
| **LinkedIn** | {social_data['linkedin']['posts']} | {self._get_status_icon(social_data['linkedin']['posts'], 3)} |
| **Facebook** | {social_data['facebook']['posts']} | {self._get_status_icon(social_data['facebook']['posts'], 3)} |
| **Instagram** | {social_data['instagram']['posts']} | {self._get_status_icon(social_data['instagram']['posts'], 3)} |
| **Twitter/X** | {social_data['twitter']['posts']} | {self._get_status_icon(social_data['twitter']['posts'], 5)} |

---

## 🚨 Bottlenecks Identified

{self._format_bottlenecks(bottlenecks)}

---

## 💡 Proactive Suggestions

### Immediate Actions
{self._format_suggestions(suggestions.get('immediate', []))}

### Process Improvements
{self._format_suggestions(suggestions.get('process', []))}

### Cost Optimization
{self._format_suggestions(suggestions.get('cost', []))}

### Growth Opportunities
{self._format_suggestions(suggestions.get('growth', []))}

---

## 🎯 Goals Progress

### Q1 2026 Objectives
| Goal | Target | Current | Progress |
|------|--------|---------|----------|
| Monthly Revenue | $10,000 | ${financial_data['revenue']:,.2f} | {self._calc_percentage(financial_data['revenue'], 10000):.1f}% |
| Task Completion | 20/week | {tasks_data['completed']} | {self._calc_percentage(tasks_data['completed'], 20):.1f}% |

---

## 📝 AI Employee Notes

{self._generate_ai_notes(tasks_data, bottlenecks)}

---

## 🔔 Approval Queue Status

**Pending Approvals:** {tasks_data.get('pending_approvals', 0)}  
**Approved (Awaiting Execution):** {tasks_data.get('approved_pending', 0)}

---

*Generated by AI Employee v1.0 (Gold Tier)*  
*Next briefing: {(period_end + timedelta(days=7)).strftime('%Y-%m-%d')}*
"""
        
        # Save briefing
        filename = f"{briefing_date}_{day_name}_Briefing.md"
        filename = filename.replace(':', '-').replace(' ', '_')
        filepath = self.briefings_dir / filename
        filepath.write_text(briefing, encoding='utf-8')
        
        self.logger.info(f"Briefing saved to: {filepath}")
        
        return briefing

    def _analyze_tasks(self, start: datetime, end: datetime) -> Dict[str, Any]:
        """Analyze completed tasks in period."""
        completed = 0
        pending = 0
        rejected = 0
        categories = {}
        pending_approvals = 0
        approved_pending = 0
        
        # Scan Done folder
        if self.done_dir.exists():
            for file in self.done_dir.iterdir():
                if file.suffix == '.md':
                    try:
                        content = file.read_text(encoding='utf-8')
                        modified = datetime.fromtimestamp(file.stat().st_mtime)
                        
                        if start <= modified <= end:
                            completed += 1
                            
                            # Extract type from frontmatter
                            type_match = re.search(r'type:\s*(\w+)', content)
                            if type_match:
                                task_type = type_match.group(1)
                                categories[task_type] = categories.get(task_type, 0) + 1
                    except Exception as e:
                        self.logger.debug(f"Error analyzing {file}: {e}")
        
        # Scan Pending_Approval folder
        pending_approval_dir = self.vault_path / 'Pending_Approval'
        if pending_approval_dir.exists():
            pending_approvals = len(list(pending_approval_dir.iterdir()))
        
        # Scan Approved folder
        approved_dir = self.vault_path / 'Approved'
        if approved_dir.exists():
            approved_pending = len(list(approved_dir.iterdir()))
        
        # Scan Needs_Action folder
        needs_action_dir = self.vault_path / 'Needs_Action'
        if needs_action_dir.exists():
            pending = len(list(needs_action_dir.iterdir()))
        
        # Scan Rejected folder
        rejected_dir = self.vault_path / 'Rejected'
        if rejected_dir.exists():
            rejected = len(list(rejected_dir.iterdir()))
        
        total = completed + pending
        completion_rate = (completed / total * 100) if total > 0 else 0
        
        return {
            'completed': completed,
            'pending': pending,
            'rejected': rejected,
            'completion_rate': completion_rate,
            'categories': categories,
            'pending_approvals': pending_approvals,
            'approved_pending': approved_pending
        }

    def _get_financial_summary(self, include_odoo: bool = True) -> Dict[str, Any]:
        """Get financial summary from Odoo or local records."""
        revenue = 0.0
        expenses = 0.0
        outstanding = 0.0
        
        if include_odoo:
            # Try to get data from Odoo MCP
            try:
                odoo_script = Path(__file__).parent.parent / 'mcp-servers' / 'odoo-mcp' / 'odoo_mcp_server.py'
                
                if odoo_script.exists():
                    sys.path.insert(0, str(odoo_script.parent))
                    from odoo_mcp_server import OdooMCPServer
                    
                    odoo = OdooMCPServer()
                    summary = odoo.get_financial_summary(days=7)
                    
                    if summary.get('success'):
                        revenue = summary['revenue']['net']
                        expenses = summary['expenses']['total']
                        outstanding = summary['receivables']['outstanding']
                        self.logger.info("Financial data fetched from Odoo")
                        
            except Exception as e:
                self.logger.debug(f"Odoo not available, using local records: {e}")
        
        # Fallback to local records
        if self.accounting_dir.exists():
            for file in self.accounting_dir.iterdir():
                if file.suffix == '.md':
                    try:
                        content = file.read_text(encoding='utf-8')
                        for line in content.split('\n'):
                            if '$' in line:
                                if 'income' in line.lower() or 'revenue' in line.lower():
                                    match = re.search(r'\$([\d,]+\.?\d*)', line)
                                    if match:
                                        revenue += float(match.group(1).replace(',', ''))
                                elif 'expense' in line.lower() or 'payment' in line.lower():
                                    match = re.search(r'\$([\d,]+\.?\d*)', line)
                                    if match:
                                        expenses += float(match.group(1).replace(',', ''))
                    except:
                        pass
        
        return {
            'revenue': revenue,
            'expenses': expenses,
            'net_profit': revenue - expenses,
            'outstanding': outstanding,
            'target': 10000.0
        }

    def _get_social_summary(self) -> Dict[str, Any]:
        """Get social media activity summary."""
        return {
            'linkedin': {'posts': 0},
            'facebook': {'posts': 0},
            'instagram': {'posts': 0},
            'twitter': {'posts': 0}
        }

    def _identify_bottlenecks(self, tasks_data: Dict) -> List[Dict]:
        """Identify bottlenecks from task data."""
        bottlenecks = []
        
        if tasks_data['completion_rate'] < 50 and tasks_data['completed'] > 0:
            bottlenecks.append({
                'type': 'low_completion',
                'severity': 'high',
                'description': f"Task completion rate is only {tasks_data['completion_rate']:.1f}%",
                'recommendation': 'Review pending tasks and prioritize or delegate'
            })
        
        if tasks_data.get('pending_approvals', 0) > 5:
            bottlenecks.append({
                'type': 'approval_backlog',
                'severity': 'medium',
                'description': f"{tasks_data['pending_approvals']} approvals pending",
                'recommendation': 'Review and approve/reject pending requests'
            })
        
        if tasks_data['pending'] > 10:
            bottlenecks.append({
                'type': 'task_backlog',
                'severity': 'medium',
                'description': f"{tasks_data['pending']} tasks in queue",
                'recommendation': 'Consider automating routine tasks'
            })
        
        return bottlenecks

    def _generate_suggestions(self, tasks_data: Dict, financial_data: Dict, 
                             bottlenecks: List) -> Dict[str, List[str]]:
        """Generate proactive suggestions."""
        suggestions = {
            'immediate': [],
            'process': [],
            'cost': [],
            'growth': []
        }
        
        if tasks_data.get('pending_approvals', 0) > 0:
            suggestions['immediate'].append(
                f"Review {tasks_data['pending_approvals']} pending approval(s) in Pending_Approval folder"
            )
        
        if financial_data.get('outstanding', 0) > 0:
            suggestions['immediate'].append(
                f"Follow up on ${financial_data['outstanding']:.2f} in outstanding invoices"
            )
        
        if tasks_data['completion_rate'] < 70 and tasks_data['completed'] > 0:
            suggestions['process'].append(
                "Implement daily task review to improve completion rate"
            )
        
        if financial_data['expenses'] > financial_data['revenue'] * 0.3 and financial_data['revenue'] > 0:
            suggestions['cost'].append(
                "Expenses exceed 30% of revenue - review subscriptions and recurring costs"
            )
        
        if tasks_data['completed'] > 20:
            suggestions['growth'].append(
                "High task volume detected - consider creating templates for common tasks"
            )
        
        return suggestions

    def _generate_executive_summary(self, tasks: Dict, financial: Dict, bottlenecks: List) -> str:
        """Generate executive summary paragraph."""
        summary_parts = []
        
        if financial['revenue'] > financial.get('target', 0) * 0.5:
            summary_parts.append("Revenue is on track for the period.")
        else:
            summary_parts.append("Revenue is below target - attention needed.")
        
        if tasks['completion_rate'] > 80:
            summary_parts.append(f"Strong task completion rate of {tasks['completion_rate']:.1f}%.")
        elif tasks['completion_rate'] > 50:
            summary_parts.append(f"Moderate task completion rate of {tasks['completion_rate']:.1f}%.")
        else:
            summary_parts.append(f"Task completion rate of {tasks['completion_rate']:.1f}% needs improvement.")
        
        if bottlenecks:
            summary_parts.append(f"{len(bottlenecks)} bottleneck(s) identified requiring attention.")
        else:
            summary_parts.append("No critical bottlenecks identified.")
        
        return " ".join(summary_parts)

    def _get_status_icon(self, value: float, target: float) -> str:
        """Get status icon based on value vs target."""
        if target == 0:
            return "➖"
        ratio = value / target if target > 0 else 0
        if ratio >= 1.0:
            return "✅"
        elif ratio >= 0.7:
            return "🟡"
        else:
            return "🔴"

    def _generate_revenue_trend(self, financial: Dict) -> str:
        """Generate revenue trend analysis."""
        if financial['revenue'] > 0:
            return f"Revenue of ${financial['revenue']:,.2f} this period vs target of ${financial.get('target', 0):,.2f}"
        return "No revenue recorded this period"

    def _format_task_categories(self, categories: Dict) -> str:
        """Format task categories table."""
        if not categories:
            return "*No tasks categorized*"
        
        lines = ["| Category | Count |", "|----------|-------|"]
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"| {cat} | {count} |")
        
        return "\n".join(lines)

    def _format_bottlenecks(self, bottlenecks: List) -> str:
        """Format bottlenecks section."""
        if not bottlenecks:
            return "✅ **No bottlenecks identified** - Operations running smoothly!"
        
        lines = []
        for i, bn in enumerate(bottlenecks, 1):
            icon = "🔴" if bn['severity'] == 'high' else "🟡"
            lines.append(f"{icon} **{bn['type'].replace('_', ' ').title()}**")
            lines.append(f"   - {bn['description']}")
            lines.append(f"   - 💡 {bn['recommendation']}")
            lines.append("")
        
        return "\n".join(lines)

    def _format_suggestions(self, suggestions: List) -> str:
        """Format suggestions list."""
        if not suggestions:
            return "*No suggestions at this time*"
        
        return "\n".join([f"- [ ] {s}" for s in suggestions])

    def _generate_ai_notes(self, tasks: Dict, bottlenecks: List) -> str:
        """Generate AI employee notes."""
        notes = []
        
        if tasks['completed'] > 0:
            notes.append(f"Successfully completed {tasks['completed']} tasks this period.")
        
        if bottlenecks:
            notes.append(f"Identified {len(bottlenecks)} area(s) for improvement. See bottlenecks section for details.")
        
        notes.append("Ready to execute approved actions in the Approved folder.")
        
        return "\n\n".join(notes) if notes else "No notes this period."

    def _calc_percentage(self, value: float, target: float) -> float:
        """Calculate percentage."""
        if target == 0:
            return 0
        return (value / target) * 100


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("CEO Briefing Generator - Gold Tier")
        print()
        print("Usage: python ceo_briefing_generator.py <vault_path> [options]")
        print()
        print("Options:")
        print("  --days N        Generate briefing for last N days (default: 7)")
        print("  --no-odoo       Don't try to fetch Odoo data")
        print()
        print("Example:")
        print("  python ceo_briefing_generator.py Vault --days 7")
        sys.exit(1)

    vault_path = sys.argv[1]
    
    days = 7
    include_odoo = True
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--days' and i + 1 < len(sys.argv):
            days = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--no-odoo':
            include_odoo = False
            i += 1
        else:
            i += 1

    try:
        generator = CEOBriefingGenerator(vault_path)
        briefing = generator.generate_briefing(days=days, include_odoo=include_odoo)
        
        print(f"[OK] CEO Briefing generated successfully!")
        print(f"Saved to: {generator.briefings_dir}")
        print()
        print("=" * 60)
        print(briefing[:2000] + "..." if len(briefing) > 2000 else briefing)
        
    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
