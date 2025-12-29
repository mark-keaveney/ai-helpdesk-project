"""Resolution response templates for the helpdesk AI.

These templates are used by the resolve_node to generate suggested responses
and action steps for helpdesk tickets.
"""

DEFAULT_RESPONSE = (
    "Hi — thanks for reporting this. "
    "Please try X then Y. If it persists, share logs/time window."
)

DEFAULT_STEPS = [
    "Check status",
    "Collect logs",
    "Apply runbook",
    "Escalate with evidence if needed",
]

