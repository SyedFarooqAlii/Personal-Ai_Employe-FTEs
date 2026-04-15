"""
Plan Generator Module

Creates and manages Plan.md files for complex multi-step tasks.
Used when AI Employee encounters tasks requiring coordination.

Usage:
    from plan_generator import create_plan, update_plan_step
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class StepStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"
    SKIPPED = "skipped"


@dataclass
class PlanStep:
    """Represents a single step in a plan."""
    number: int
    description: str
    status: StepStatus
    notes: str = ""
    dependencies: List[int] = None


@dataclass
class Plan:
    """Represents a complete plan."""
    objective: str
    created: str
    status: str
    steps: List[PlanStep]
    priority: str = "normal"
    resources: List[str] = None
    dependencies: Dict[int, List[int]] = None


class PlanGenerator:
    """Generates and manages action plans."""
    
    def __init__(self, vault_path: str):
        """
        Initialize the plan generator.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.plans_dir = self.vault_path / 'Plans'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.logs_dir = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.plans_dir, self.needs_action, 
                       self.done, self.logs_dir]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('PlanGenerator')
    
    def create(self, objective: str, steps: List[str],
               priority: str = "normal",
               dependencies: Dict[int, List[int]] = None,
               resources: List[str] = None,
               related_action: Optional[Path] = None) -> Optional[Path]:
        """
        Create a new plan.
        
        Args:
            objective: The main objective
            steps: List of step descriptions
            priority: Priority level (low, normal, high, urgent)
            dependencies: Dict mapping step numbers to their dependencies
            resources: List of resource URLs or paths
            related_action: Path to related action file in Needs_Action
            
        Returns:
            Path to created plan file
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_obj = "".join(c for c in objective if c.isalnum() or c in ' -_')[:40]
            filename = f"PLAN_{timestamp}_{safe_obj}.md"
            filepath = self.plans_dir / filename
            
            # Create plan steps
            plan_steps = []
            for i, step_desc in enumerate(steps, 1):
                plan_steps.append(PlanStep(
                    number=i,
                    description=step_desc,
                    status=StepStatus.PENDING,
                    dependencies=dependencies.get(i, []) if dependencies else []
                ))
            
            # Generate content
            content = self._generate_plan_content(
                objective=objective,
                steps=plan_steps,
                priority=priority,
                resources=resources,
                dependencies=dependencies,
                related_action=related_action
            )
            
            filepath.write_text(content, encoding='utf-8')
            
            self.logger.info(f"Created plan: {filename}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error creating plan: {e}")
            return None
    
    def _generate_plan_content(self, objective: str, steps: List[PlanStep],
                                priority: str, resources: List[str] = None,
                                dependencies: Dict[int, List[int]] = None,
                                related_action: Optional[Path] = None) -> str:
        """Generate markdown content for a plan."""
        timestamp = datetime.now().isoformat()
        
        # Calculate stats
        total_steps = len(steps)
        completed = sum(1 for s in steps if s.status == StepStatus.DONE)
        
        # Frontmatter
        content = f"""---
type: plan
objective: {objective}
created: {timestamp}
status: in_progress
priority: {priority}
estimated_steps: {total_steps}
completed_steps: {completed}
"""
        
        if related_action:
            content += f"related_action: {related_action.name}\n"
        
        content += "---\n\n"
        
        # Title
        content += f"# Plan: {objective}\n\n"
        
        # Objective section
        content += "## Objective\n\n"
        content += f"{objective}\n\n"
        
        # Steps table
        content += "## Steps\n\n"
        content += "| # | Task | Status | Notes |\n"
        content += "|---|------|--------|-------|\n"
        
        status_icons = {
            StepStatus.PENDING: "⏳",
            StepStatus.IN_PROGRESS: "🔄",
            StepStatus.DONE: "✅",
            StepStatus.BLOCKED: "🚫",
            StepStatus.SKIPPED: "⏭️"
        }
        
        for step in steps:
            icon = status_icons.get(step.status, "⏳")
            notes = step.notes.replace('\n', ' ')[:50] if step.notes else ""
            content += f"| {step.number} | {step.description} | {icon} | {notes} |\n"
        
        content += "\n"
        
        # Dependencies section
        if dependencies:
            content += "## Dependencies\n\n"
            for step_num, deps in dependencies.items():
                if deps:
                    deps_str = ', '.join(f"Step {d}" for d in deps)
                    content += f"- Step {step_num} depends on: {deps_str}\n"
            content += "\n"
        
        # Resources section
        if resources:
            content += "## Resources\n\n"
            for resource in resources:
                content += f"- {resource}\n"
            content += "\n"
        
        # Related action section
        if related_action:
            content += f"## Related Action\n\n"
            content += f"This plan was created from: `{related_action.name}`\n\n"
        
        # Notes section
        content += """## Notes

```
Add progress notes here...
```

"""
        
        # Footer
        content += "---\n*Created by Plan Generator v0.1 (Silver Tier)*\n"
        
        return content
    
    def update_step(self, plan_file: Path, step_number: int,
                    status: Optional[str] = None,
                    notes: Optional[str] = None) -> bool:
        """
        Update a step in a plan.
        
        Args:
            plan_file: Path to the plan file
            step_number: Step number to update
            status: New status (optional)
            notes: New notes (optional)
            
        Returns:
            True if successful
        """
        try:
            content = plan_file.read_text(encoding='utf-8')
            
            # Parse and update would be complex, so we'll use a simpler approach
            # In production, use proper markdown parsing
            
            # Update completed_steps in frontmatter
            if status == "done":
                # Increment completed_steps
                content = self._increment_completed_steps(content)
            
            plan_file.write_text(content, encoding='utf-8')
            self.logger.info(f"Updated step {step_number} in {plan_file.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating step: {e}")
            return False
    
    def _increment_completed_steps(self, content: str) -> str:
        """Increment the completed_steps counter in frontmatter."""
        lines = content.split('\n')
        new_lines = []
        
        for line in lines:
            if 'completed_steps:' in line:
                try:
                    current = int(line.split(':')[1].strip())
                    line = f"completed_steps: {current + 1}"
                except:
                    pass
            new_lines.append(line)
        
        return '\n'.join(new_lines)
    
    def get_status(self, plan_file: Path) -> Dict[str, Any]:
        """Get plan status summary."""
        try:
            content = plan_file.read_text(encoding='utf-8')
            
            # Parse frontmatter
            status = {
                'file': plan_file.name,
                'objective': '',
                'total_steps': 0,
                'completed': 0,
                'status': 'unknown'
            }
            
            in_frontmatter = False
            for line in content.split('\n'):
                if line.startswith('---'):
                    in_frontmatter = not in_frontmatter
                    continue
                
                if in_frontmatter:
                    if 'objective:' in line:
                        status['objective'] = line.split(':')[1].strip()
                    elif 'estimated_steps:' in line:
                        status['total_steps'] = int(line.split(':')[1].strip())
                    elif 'completed_steps:' in line:
                        status['completed'] = int(line.split(':')[1].strip())
                    elif 'status:' in line and 'in_progress' not in line:
                        status['status'] = line.split(':')[1].strip()
            
            return status
            
        except Exception as e:
            self.logger.error(f"Error getting status: {e}")
            return {'error': str(e)}
    
    def get_all_plans(self) -> List[Path]:
        """Get all plan files."""
        try:
            files = [f for f in self.plans_dir.iterdir() 
                    if f.is_file() and f.suffix == '.md']
            return sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)
        except Exception as e:
            self.logger.error(f"Error getting plans: {e}")
            return []
    
    def complete_plan(self, plan_file: Path) -> bool:
        """Move completed plan to Done folder."""
        try:
            dest = self.done / plan_file.name
            plan_file.replace(dest)
            self.logger.info(f"Completed plan: {plan_file.name}")
            return True
        except Exception as e:
            self.logger.error(f"Error completing plan: {e}")
            return False


# Convenience functions
def create_plan(vault_path: str, objective: str, steps: List[str],
                **kwargs) -> Optional[Path]:
    """Create a new plan."""
    generator = PlanGenerator(vault_path)
    return generator.create(objective, steps, **kwargs)


def update_plan_step(plan_file: Path, step_number: int,
                     status: Optional[str] = None,
                     notes: Optional[str] = None) -> bool:
    """Update a plan step."""
    generator = PlanGenerator(plan_file.parent.parent)
    return generator.update_step(plan_file, step_number, status, notes)


def get_plan_status(plan_file: Path) -> Dict[str, Any]:
    """Get plan status."""
    generator = PlanGenerator(plan_file.parent.parent)
    return generator.get_status(plan_file)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python plan_generator.py <vault_path> [command]")
        print("Commands: status, list, test")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "status"
    
    generator = PlanGenerator(vault_path)
    
    if command == "list":
        plans = generator.get_all_plans()
        print(f"Plans ({len(plans)}):")
        for plan in plans[:10]:
            status = generator.get_status(plan)
            print(f"  - {plan.name}: {status.get('completed', 0)}/{status.get('total_steps', 0)}")
    
    elif command == "test":
        plan = generator.create(
            objective="Test Plan",
            steps=["Step 1", "Step 2", "Step 3"],
            priority="normal"
        )
        if plan:
            print(f"Created: {plan}")
