"""Tests for the optional Supabase saving, using a fake client (no internet, no real keys)."""
from recommendation import create_recommendation
from review import review_recommendation
from rules_engine import calculate_inventory_metrics
from storage import (
    RECOMMENDATION_FIELDS, connect, load_pending, safe, save_recommendations,
    save_review, save_upload,
)


class FakeQuery:
    def __init__(self, db, table):
        self.db, self.table, self.op, self.payload, self.filters = db, table, None, None, []

    def insert(self, payload):
        self.op, self.payload = "insert", payload
        return self

    def update(self, payload):
        self.op, self.payload = "update", payload
        return self

    def select(self, columns):
        self.op = "select"
        return self

    def eq(self, column, value):
        self.filters.append((column, value))
        return self

    def execute(self):
        self.db.calls.append((self.table, self.op, self.payload, self.filters))
        if self.db.fail:
            raise ConnectionError("secret-key-123")
        result = type("Result", (), {})()
        result.data = self.db.rows
        return result


class FakeDB:
    def __init__(self, fail=False, rows=None):
        self.calls, self.fail, self.rows = [], fail, rows or []

    def table(self, name):
        return FakeQuery(self, name)


ITEM = {"item_name": "AA Batteries", "current_stock": 10, "units_sold_30d": 90,
        "supplier_cost": 9.99, "profit_margin": None, "missing_fields": ["profit_margin"],
        "source_filename": "inv.csv", "row_number": 2, "upload_id": "u1",
        "upload_date": "2026-11-19"}


def make_rec():
    return create_recommendation(ITEM, calculate_inventory_metrics(ITEM), "Because.", "AI")


def test_connect_off_without_settings(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    client, note = connect(use_env_file=False)
    assert client is None and "OFF" in note


def test_connect_with_settings_never_shows_the_key(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://x.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "secret-key-123")
    client, note = connect(use_env_file=False, client_factory=lambda u, k: FakeDB())
    assert client is not None and "ON" in note and "secret-key-123" not in note


def test_connect_failure_reports_type_only(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://x.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "secret-key-123")

    def broken(url, key):
        raise ValueError("bad key secret-key-123")

    client, note = connect(use_env_file=False, client_factory=broken)
    assert client is None and "ValueError" in note and "secret-key-123" not in note


def test_save_upload_row():
    db = FakeDB()
    save_upload(db, [ITEM, ITEM], "manager", 1)
    table, op, payload, _ = db.calls[0]
    assert (table, op) == ("uploads", "insert")
    assert payload["upload_id"] == "u1" and payload["total_items"] == 2
    assert payload["flagged_items"] == 1 and payload["uploaded_by"] == "manager"


def test_recommendations_are_saved_without_supplier_cost():
    db = FakeDB()
    save_recommendations(db, [make_rec()])
    table, op, rows, _ = db.calls[0]
    assert (table, op) == ("recommendations", "insert")
    assert set(rows[0]) == set(RECOMMENDATION_FIELDS)
    assert "supplier_cost" not in rows[0] and "9.99" not in str(rows)


def test_nothing_saved_for_empty_list():
    db = FakeDB()
    save_recommendations(db, [])
    assert db.calls == []


def test_review_updates_status_and_adds_log_row():
    db, rec, log = FakeDB(), make_rec(), []
    entry = review_recommendation(rec, "modify", log, quantity=40, reason="Promo", reviewer="manager")
    save_review(db, rec, entry)
    (t1, op1, upd, filters), (t2, op2, row, _) = db.calls
    assert (t1, op1) == ("recommendations", "update")
    assert upd == {"status": "modified", "modified_quantity": 40, "review_reason": "Promo"}
    assert filters == [("id", rec["id"])]
    assert (t2, op2) == ("review_log", "insert")
    assert row["reviewer"] == "manager" and row["new_quantity"] == 40 and row["original_quantity"] == 32


def test_load_pending_filters_by_status_and_upload():
    db = FakeDB(rows=[{"id": "a"}])
    assert load_pending(db, "u1") == [{"id": "a"}]
    assert db.calls[0][3] == [("status", "pending review"), ("upload_id", "u1")]


def test_failed_save_does_not_crash_and_hides_the_message():
    shown = []
    ok = safe("the decision", save_recommendations, FakeDB(fail=True), [make_rec()], show=shown.append)
    assert ok is False
    assert "ConnectionError" in shown[0] and "secret-key-123" not in shown[0]


def test_successful_save_is_silent():
    shown = []
    assert safe("x", save_recommendations, FakeDB(), [make_rec()], show=shown.append) is True
    assert shown == []
    