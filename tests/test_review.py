"""Tests for Store Manager review (FR-06, NFR-04, NFR-06, NFR-07; T-06)."""
from datetime import datetime

import pytest

from recommendation import (
    STATUS_APPROVED, STATUS_MODIFIED, STATUS_PENDING, STATUS_REJECTED, create_recommendation,
)
from review import count_by_status, final_quantity, review_recommendation
from review_cli import run_review_session, show_review_summary
from rules_engine import calculate_inventory_metrics


def make(stock=10, units=90, name="AA Batteries"):
    item = {"item_name": name, "current_stock": stock, "units_sold_30d": units,
            "source_filename": "inv.csv", "row_number": 2, "upload_id": "u1",
            "upload_date": "2026-11-10"}
    return create_recommendation(item, calculate_inventory_metrics(item), "Because.", "AI")


def test_approve_keeps_suggested_quantity():
    rec, log = make(), []
    review_recommendation(rec, "approve", log)
    assert rec["status"] == STATUS_APPROVED
    assert final_quantity(rec) == 32


def test_reject_with_and_without_reason():
    rec, log = make(), []
    review_recommendation(rec, "reject", log, reason="Supplier is closed")
    assert rec["status"] == STATUS_REJECTED
    assert rec["review_reason"] == "Supplier is closed"
    assert final_quantity(rec) is None
    other = make()
    review_recommendation(other, "reject", log)
    assert other["status"] == STATUS_REJECTED


def test_modify_stores_new_quantity_and_reason_and_keeps_original():
    rec, log = make(), []
    review_recommendation(rec, "modify", log, quantity=50, reason="Long lead time")
    assert rec["status"] == STATUS_MODIFIED
    assert rec["modified_quantity"] == 50
    assert rec["original_quantity"] == 32
    assert rec["justification"] == "Because."
    assert rec["review_reason"] == "Long lead time"
    assert final_quantity(rec) == 50


@pytest.mark.parametrize("quantity, reason", [
    (50, None), (50, ""), (50, "   "), (None, "why"), (0, "why"), (-5, "why"),
    (2.5, "why"), ("50", "why"), (True, "why"),
])
def test_bad_modify_is_rejected_and_changes_nothing(quantity, reason):
    rec, log = make(), []
    with pytest.raises(ValueError):
        review_recommendation(rec, "modify", log, quantity=quantity, reason=reason)
    assert rec["status"] == STATUS_PENDING
    assert rec["modified_quantity"] is None
    assert log == []


@pytest.mark.parametrize("first", ["approve", "reject"])
def test_already_decided_cannot_be_reviewed_again(first):
    rec, log = make(), []
    review_recommendation(rec, first, log)
    status = rec["status"]
    with pytest.raises(ValueError, match="already decided"):
        review_recommendation(rec, "approve", log)
    assert rec["status"] == status
    assert len(log) == 1


def test_unknown_action_is_rejected():
    with pytest.raises(ValueError):
        review_recommendation(make(), "delete", [])


def test_manager_review_item_cannot_be_approved_without_quantity_but_can_be_modified():
    rec, log = make(stock=0, units=0, name="Tennis Balls"), []
    assert rec["original_quantity"] is None
    with pytest.raises(ValueError, match="no suggested quantity"):
        review_recommendation(rec, "approve", log)
    review_recommendation(rec, "modify", log, quantity=24, reason="Seasonal item")
    assert rec["status"] == STATUS_MODIFIED
    assert final_quantity(rec) == 24


def test_log_entry_records_who_when_why():
    rec, log = make(), []
    when = datetime(2026, 11, 10, 18, 0, 0)
    review_recommendation(rec, "modify", log, quantity=40, reason="Promo", now=when)
    entry = log[0]
    assert entry["recommendation_id"] == rec["id"]
    assert entry["item_name"] == "AA Batteries"
    assert entry["action"] == "modify"
    assert (entry["old_status"], entry["new_status"]) == (STATUS_PENDING, STATUS_MODIFIED)
    assert (entry["original_quantity"], entry["new_quantity"]) == (32, 40)
    assert entry["reason"] == "Promo"
    assert entry["reviewer"] == "Store Manager"
    assert entry["timestamp"] == "2026-11-10T18:00:00"


def test_count_by_status():
    recs, log = [make(), make(), make()], []
    review_recommendation(recs[0], "approve", log)
    review_recommendation(recs[1], "reject", log)
    counts = count_by_status(recs)
    assert counts == {STATUS_PENDING: 1, STATUS_APPROVED: 1, STATUS_REJECTED: 1, STATUS_MODIFIED: 0}


# ---- the menu ----

def run_menu(recs, answers):
    log, shown = [], []
    replies = iter(answers)
    run_review_session(recs, log, ask=lambda prompt: next(replies), show=shown.append)
    return log, shown


def test_menu_approve_modify_reject_skip():
    recs = [make(name=n) for n in ("A", "B", "C", "D")]
    log, _ = run_menu(recs, ["a", "m", "60", "Promo", "r", "No budget", "s"])
    assert [r["status"] for r in recs] == [
        STATUS_APPROVED, STATUS_MODIFIED, STATUS_REJECTED, STATUS_PENDING]
    assert len(log) == 3


def test_menu_reasks_after_bad_input_and_missing_reason():
    rec = make()
    log, shown = run_menu([rec], ["x", "m", "abc", "m", "50", "", "m", "50", "Because", ])
    assert rec["status"] == STATUS_MODIFIED
    assert any("Not allowed" in line for line in shown)
    assert any("not a whole number" in line for line in shown)


def test_menu_quit_leaves_the_rest_pending():
    recs = [make(), make()]
    run_menu(recs, ["a", "q"])
    assert [r["status"] for r in recs] == [STATUS_APPROVED, STATUS_PENDING]


def test_menu_skips_already_decided_items():
    rec, log = make(), []
    review_recommendation(rec, "approve", log)
    _log, shown = run_menu([rec], [])
    assert any("0 pending" in line for line in shown)


def test_summary_lists_counts_and_log():
    recs, log, shown = [make(), make()], [], []
    review_recommendation(recs[0], "approve", log)
    show_review_summary(recs, log, show=shown.append)
    text = "\n".join(shown)
    assert "approved: 1" in text and "pending review: 1" in text
    assert "AA Batteries" in text and "never places an order" not in text
    assert "outside this system" in text


def test_menu_calls_on_decision_after_each_recorded_decision():
    recs, seen = [make(name="A"), make(name="B")], []
    log = []
    replies = iter(["a", "s"])
    run_review_session(recs, log, ask=lambda p: next(replies), show=lambda m: None,
                       on_decision=lambda rec, entry: seen.append((rec["item_name"], entry["action"])))
    assert seen == [("A", "approve")]