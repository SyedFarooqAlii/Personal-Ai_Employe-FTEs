---
name: plan-generator
description: |
  Generate Plan.md files for complex tasks. Creates structured plans
  with objectives, steps, dependencies, and progress tracking.
  Used when AI Employee encounters multi-step tasks requiring coordination.
---

# Plan Generator Skill

Create structured action plans for complex tasks.

## Plan File Format

```markdown
---
type: plan
objective: Process Q1 Financial Reports
created: 2026-02-28T10:30:00Z
status: in_progress
priority: high
estimated_steps: 5
completed_steps: 2
---

# Plan: Process Q1 Financial Reports

## Objective

Complete Q1 financial report processing including categorization, 
reconciliation, and summary generation.

## Steps

| # | Task | Status | Notes |
|---|------|--------|-------|
| 1 | Gather all Q1 bank statements | ✅ Done | Downloaded from portal |
| 2 | Categorize transactions | ✅ Done | 847 transactions |
| 3 | Reconcile with accounting | 🔄 In Progress | 90% complete |
| 4 | Generate summary report | ⏳ Pending | Waiting for reconciliation |
| 5 | Send to accountant for review | ⏳ Pending | |

## Dependencies

- Step 4 depends on Step 3 completion
- Step 5 depends on Step 4 completion

## Resources

- Bank portal: https://bank.example.com
- Accounting folder: `Vault/Accounting/Q1_2026/`

## Notes

```
Add progress notes here...
```

---
*Created by Plan Generator v0.1*
```

## Usage

### Create Plan

```python
from plan_generator import create_plan

plan_file = create_plan(
    vault_path="Vault",
    objective="Process Q1 Financial Reports",
    steps=[
        "Gather all Q1 bank statements",
        "Categorize transactions",
        "Reconcile with accounting",
        "Generate summary report",
        "Send to accountant for review"
    ],
    priority="high"
)
```

### Update Plan Progress

```python
from plan_generator import update_plan_step

update_plan_step(
    plan_file=plan_file,
    step_number=3,
    status="in_progress",
    notes="Working on final reconciliation"
)
```

### Get Plan Status

```python
from plan_generator import get_plan_status

status = get_plan_status(plan_file)
print(f"Progress: {status['completed']}/{status['total']} steps")
```

## Integration with AI Employee

When Qwen Code encounters a complex task:

1. **Create Plan** in `Plans/` folder
2. **Link Plan** from original action file
3. **Update Progress** as steps complete
4. **Move to Done** when all steps complete

## Scripts

### plan_generator.py

Main plan generation module.

```python
from plan_generator import (
    create_plan,
    update_plan_step,
    get_plan_status,
    get_all_plans,
    PlanGenerator
)

# Use the generator
generator = PlanGenerator("Vault")

# Create new plan
plan = generator.create(
    objective="Launch marketing campaign",
    steps=["Research", "Create content", "Schedule posts", "Monitor"],
    dependencies={3: [2], 4: [3]}  # Step 3 needs 2, Step 4 needs 3
)
```
