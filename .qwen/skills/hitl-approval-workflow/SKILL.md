---
name: hitl-approval-workflow
description: |
  Human-in-the-Loop (HITL) approval workflow for sensitive actions.
  Creates approval request files in Pending_Approval folder,
  monitors for approvals, and triggers actions when approved.
  
  Use for: payments, sending emails, social media posts, any sensitive action.
---

# HITL Approval Workflow Skill

Manage human approval for sensitive AI actions.

## Overview

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│ AI Employee │────▶│ Pending_Approval │────▶│   Human     │
│  (Qwen)     │     │   Request File   │     │   Review    │
└─────────────┘     └──────────────────┘     └──────┬──────┘
                                                    │
                    ┌──────────────────┐            │
                    │   Execute Action │◀───────────┘
                    │   (if approved)  │      Move to Approved/
                    └──────────────────┘
```

## Approval Request File Format

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
reason: Invoice #1234 payment
created: 2026-02-28T10:30:00Z
expires: 2026-03-01T10:30:00Z
status: pending
---

# Approval Request: Payment to Client A

## Action Details
- **Type:** Payment
- **Amount:** $500.00
- **Recipient:** Client A (Bank: XXXX1234)
- **Reference:** Invoice #1234
- **Reason:** Monthly service payment

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.

## Deadline
This request expires on: 2026-03-01 10:30 AM
```

## Usage

### Create Approval Request

```python
from hitl_approval import create_approval_request

# Payment approval
create_approval_request(
    vault_path="Vault",
    action_type="payment",
    amount=500.00,
    recipient="Client A",
    reason="Invoice #1234",
    details={"bank": "XXXX1234", "reference": "INV-001"}
)

# Email send approval
create_approval_request(
    vault_path="Vault",
    action_type="send_email",
    to="client@example.com",
    subject="Invoice #1234",
    body="Please find attached...",
    attachments=["invoice.pdf"]
)
```

### Check for Approvals

```python
from hitl_approval import get_approved_items, get_pending_requests

# Get all pending approvals
pending = get_pending_requests("Vault")
print(f"Pending approvals: {len(pending)}")

# Get approved items ready for execution
approved = get_approved_items("Vault")
for item in approved:
    execute_action(item)
```

### Execute Approved Actions

```python
from hitl_approval import execute_approved_action

for action in get_approved_items("Vault"):
    result = execute_approved_action(action)
    if result.success:
        move_to_done(action)
    else:
        log_error(action, result.error)
```

## Action Types

| Type | Description | Required Fields |
|------|-------------|-----------------|
| `payment` | Send payment | amount, recipient, reason |
| `send_email` | Send email | to, subject, body |
| `social_post` | Post to social media | platform, content |
| `file_operation` | Delete/move files | operation, path |
| `api_call` | External API | endpoint, method, data |

## Scripts

### hitl_approval.py

Main HITL workflow module.

```python
# Import the module
from hitl_approval import (
    create_approval_request,
    get_pending_requests,
    get_approved_items,
    execute_approved_action,
    ApprovalWorkflow
)

# Use the workflow class
workflow = ApprovalWorkflow("Vault")

# Create approval
workflow.request_approval(
    action_type="payment",
    data={"amount": 500, "recipient": "Vendor X"}
)

# Check status
pending = workflow.get_pending()
approved = workflow.get_approved()
```

## Integration with AI Employee

### In Qwen Code Prompts

```
For sensitive actions:
1. Create approval request in Pending_Approval/
2. Do NOT execute without approval
3. Update Dashboard with pending count
4. Wait for human to move file to Approved/
```

### In Orchestrator

```python
# Check for approved items
approved = get_approved_items(vault_path)

for action in approved:
    # Execute the approved action
    result = execute_action(action)
    
    # Log and move to Done
    if result.success:
        move_to_done(action)
```

## Approval Thresholds

Configure automatic approval thresholds in Company_Handbook.md:

```markdown
## Payment Thresholds

| Action | Auto-Approve | Require Approval |
|--------|--------------|------------------|
| Recurring payments | < $50 | ≥ $50 or new payee |
| One-time payments | < $25 | ≥ $25 |
| Refunds | < $25 | ≥ $25 |
```

## Expiration Handling

Approval requests can have expiration dates:

```python
create_approval_request(
    ...,
    expires_in_hours=24  # Expires in 24 hours
)
```

Expired requests are:
1. Moved to `Rejected/` automatically
2. Logged in audit trail
3. Notified to AI for re-creation if needed

## Audit Logging

All approval actions are logged:

```json
{
  "timestamp": "2026-02-28T10:30:00Z",
  "action_type": "approval_created",
  "request_id": "APPROVAL_payment_client_a",
  "details": {"amount": 500, "recipient": "Client A"},
  "status": "pending"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Approval not detected | Check file is in correct folder |
| Action not executing | Verify approval file format |
| Expired requests | Check system clock, re-create request |
| Duplicate approvals | Check processed_ids tracking |
