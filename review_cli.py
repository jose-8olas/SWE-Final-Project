"""Simple text menu for the Store Manager review. Input and output are passed in so the
menu can be tested without a keyboard."""
from recommendation import STATUS_PENDING
from review import (
    ACTION_APPROVE, ACTION_MODIFY, ACTION_REJECT, count_by_status, final_quantity,
    review_recommendation,
)


def _show(recommendation, show):
    show("\n----------------------------------------")
    show(f"{recommendation['item_name']}  ({recommendation['recommendation_type']})")
    show(f"  Source: {recommendation['source_filename']}, row {recommendation['source_row']}"
         f"  | upload {recommendation['upload_id']} on {recommendation['upload_date']}")
    show(f"  Current stock: {recommendation['current_stock']}"
         f"  | Days left: {recommendation['days_left']}")
    show(f"  Suggested reorder: {recommendation['original_quantity']}")
    if recommendation["missing_fields"]:
        show(f"  Missing data: {', '.join(recommendation['missing_fields'])}")
    if recommendation["justification"]:
        show(f"  {recommendation['justification_source']}: {recommendation['justification']}")
    else:
        show("  No suggested quantity: the manager must set one (Modify).")


def _ask_quantity(ask, show):
    text = ask("  New quantity: ").strip()
    try:
        return int(text)
    except ValueError:
        show("  That is not a whole number.")
        return None


def run_review_session(recommendations, review_log, ask=input, show=print,
                       reviewer="Store Manager", on_decision=None):
    """Go through pending recommendations one by one. Returns when done or on quit.

    on_decision(recommendation, log_entry), if given, is called after each recorded decision
    (version 2 uses it to save the decision to Supabase)."""
    pending = [r for r in recommendations if r["status"] == STATUS_PENDING]
    show(f"\n=== STORE MANAGER REVIEW: {len(pending)} pending ===")
    show("The system only records your decision. It never places an order.")

    for recommendation in pending:
        _show(recommendation, show)
        while True:
            choice = ask("  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > ").strip().lower()
            try:
                if choice in ("a", "approve"):
                    review_recommendation(recommendation, ACTION_APPROVE, review_log,
                                          reviewer=reviewer)
                elif choice in ("m", "modify"):
                    quantity = _ask_quantity(ask, show)
                    if quantity is None:
                        continue
                    reason = ask("  Reason (required): ")
                    review_recommendation(recommendation, ACTION_MODIFY, review_log,
                                          quantity=quantity, reason=reason, reviewer=reviewer)
                elif choice in ("r", "reject"):
                    reason = ask("  Reason (optional): ")
                    review_recommendation(recommendation, ACTION_REJECT, review_log,
                                          reason=reason, reviewer=reviewer)
                elif choice in ("s", "skip"):
                    break
                elif choice in ("q", "quit"):
                    return
                else:
                    show("  Please type a, m, r, s or q.")
                    continue
            except ValueError as error:
                show(f"  Not allowed: {error}")
                continue
            show(f"  Recorded: {recommendation['status']}")
            if on_decision:
                on_decision(recommendation, review_log[-1])
            break


def show_review_summary(recommendations, review_log, show=print):
    counts = count_by_status(recommendations)
    show("\n--- REVIEW SUMMARY ---")
    for status, number in counts.items():
        show(f"{status}: {number}")
    show("\n--- REVIEW LOG ---")
    if not review_log:
        show("(no decisions recorded)")
    for entry in review_log:
        quantity = f" -> {entry['new_quantity']}" if entry["new_quantity"] is not None else ""
        reason = f" | reason: {entry['reason']}" if entry["reason"] else ""
        show(f"{entry['timestamp']} | {entry['reviewer']} | {entry['item_name']} | "
             f"{entry['action']}{quantity} | {entry['old_status']} -> {entry['new_status']}{reason}")
    for recommendation in recommendations:
        quantity = final_quantity(recommendation)
        if quantity is not None:
            show(f"Final quantity for {recommendation['item_name']}: {quantity} "
                 "(the manager places any order outside this system)")