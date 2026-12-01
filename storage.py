"""Optional saving to Supabase (version 2). The Rules Engine, AI step and review logic are
unchanged: they work on plain dictionaries, and this file only copies the results to the database.

Saved: uploads, recommendations, and every review decision (review_log).
NEVER saved: supplier_cost (recommendations do not contain it).

Settings (in .env, never in the code or on GitHub): SUPABASE_URL and SUPABASE_KEY.
If they are missing, or the 'supabase' package is not installed, the program still runs
exactly like version 1 and nothing is saved.
A failed save never stops the program or changes the in-memory results.
"""
import os

RECOMMENDATION_FIELDS = (
    "id", "item_name", "current_stock", "average_daily_sales", "days_left", "profit_margin",
    "recommendation_type", "original_quantity", "modified_quantity", "justification",
    "justification_source", "missing_fields", "status", "review_reason", "source_filename",
    "source_row", "upload_id", "upload_date",
)
REVIEW_FIELDS = (
    "recommendation_id", "item_name", "action", "old_status", "new_status",
    "original_quantity", "new_quantity", "reason", "reviewer", "timestamp",
)


def connect(use_env_file=True, client_factory=None):
    """Return (client, note). client is None when Supabase cannot be used."""
    if use_env_file:
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            pass

    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
    if not url or not key:
        return None, "Saving to Supabase: OFF (SUPABASE_URL / SUPABASE_KEY not set)"

    if client_factory is None:
        try:
            from supabase import create_client
        except ImportError:
            return None, "Saving to Supabase: OFF (the 'supabase' package is not installed)"
        client_factory = create_client

    try:
        return client_factory(url, key), "Saving to Supabase: ON"
    except Exception as error:  # type only: messages could contain parts of a key
        return None, f"Saving to Supabase: OFF (could not connect: {type(error).__name__})"


def save_upload(client, items, uploaded_by, flagged_count):
    """One row per upload. items is the list returned by load_inventory()."""
    first = items[0]
    client.table("uploads").insert({
        "upload_id": first["upload_id"],
        "source_filename": first["source_filename"],
        "upload_date": first["upload_date"],
        "uploaded_by": uploaded_by,
        "total_items": len(items),
        "flagged_items": flagged_count,
    }).execute()


def save_recommendations(client, recommendations):
    """Insert the recommendations (only the known fields, so supplier_cost can never leak)."""
    if not recommendations:
        return
    rows = [{field: rec[field] for field in RECOMMENDATION_FIELDS} for rec in recommendations]
    client.table("recommendations").insert(rows).execute()


def save_review(client, recommendation, entry):
    """Save one decision: update the recommendation's status and add a review_log row."""
    client.table("recommendations").update({
        "status": recommendation["status"],
        "modified_quantity": recommendation["modified_quantity"],
        "review_reason": recommendation["review_reason"],
    }).eq("id", recommendation["id"]).execute()
    client.table("review_log").insert({field: entry[field] for field in REVIEW_FIELDS}).execute()


def load_pending(client, upload_id=None):
    """Recommendations still waiting for a decision (optionally for one upload)."""
    query = client.table("recommendations").select("*").eq("status", "pending review")
    if upload_id:
        query = query.eq("upload_id", upload_id)
    return query.execute().data


def safe(label, function, *args, show=print):
    """Run a save step. On failure, print only the error type and carry on. Returns True/False."""
    try:
        function(*args)
        return True
    except Exception as error:
        show(f"   (could not save {label} to Supabase: {type(error).__name__}; "
             "the result is still kept in memory)")
        return False