"""Store Manager review of recommendations (FR-06, NFR-04, NFR-06).

Functions only. A recommendation always has exactly one status. The system records the
decision; it never places an order. The original quantity and justification are never
overwritten, so the history stays intact.
"""
from datetime import datetime

from recommendation import (
    STATUS_APPROVED, STATUS_MODIFIED, STATUS_PENDING, STATUS_REJECTED,
)

ACTION_APPROVE = "approve"
ACTION_REJECT = "reject"
ACTION_MODIFY = "modify"
ACTIONS = (ACTION_APPROVE, ACTION_REJECT, ACTION_MODIFY)

DEFAULT_REVIEWER = "Store Manager"


def _clean_reason(reason):
    return reason.strip() if isinstance(reason, str) else ""


def review_recommendation(recommendation, action, review_log, quantity=None,
                          reason=None, reviewer=DEFAULT_REVIEWER, now=None):
    """Apply one decision to a recommendation and add an entry to review_log.

    Raises ValueError (and changes nothing) when the decision is not allowed:
    - the recommendation was already decided,
    - the action is unknown,
    - a modification has no reason or no valid quantity,
    - a manager-review item (no suggested quantity) is approved without a quantity.
    Returns the new log entry.
    """
    if recommendation["status"] != STATUS_PENDING:
        raise ValueError(
            f"This recommendation was already decided ({recommendation['status']}); "
            "it cannot be reviewed again."
        )
    if action not in ACTIONS:
        raise ValueError(f"Unknown action '{action}'. Use approve, reject or modify.")

    reason = _clean_reason(reason)
    new_quantity = None

    if action == ACTION_MODIFY:
        if not reason:
            raise ValueError("A modification needs a reason.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
            raise ValueError("A modification needs a whole-number quantity of at least 1.")
        new_quantity = quantity
        new_status = STATUS_MODIFIED
    elif action == ACTION_APPROVE:
        if recommendation["original_quantity"] is None:
            raise ValueError(
                "This item has no suggested quantity. Use modify to set a quantity."
            )
        new_status = STATUS_APPROVED
    else:
        new_status = STATUS_REJECTED

    old_status = recommendation["status"]
    recommendation["status"] = new_status
    if action == ACTION_MODIFY:
        recommendation["modified_quantity"] = new_quantity
        recommendation["review_reason"] = reason
    elif reason:
        recommendation["review_reason"] = reason

    entry = {
        "recommendation_id": recommendation["id"],
        "item_name": recommendation["item_name"],
        "action": action,
        "old_status": old_status,
        "new_status": new_status,
        "original_quantity": recommendation["original_quantity"],
        "new_quantity": new_quantity,
        "reason": reason or None,
        "reviewer": reviewer,
        "timestamp": (now or datetime.now()).isoformat(timespec="seconds"),
    }
    review_log.append(entry)
    return entry


def final_quantity(recommendation):
    """The quantity the manager ended up with (None if rejected or never set)."""
    if recommendation["status"] == STATUS_MODIFIED:
        return recommendation["modified_quantity"]
    if recommendation["status"] == STATUS_APPROVED:
        return recommendation["original_quantity"]
    return None


def count_by_status(recommendations):
    counts = {s: 0 for s in (STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED, STATUS_MODIFIED)}
    for recommendation in recommendations:
        counts[recommendation["status"]] += 1
    return counts