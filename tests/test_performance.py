"""T-01 (NFR-01): a valid 50-item CSV gets all its recommendations within 20 seconds.

No internet or real key is used. A fake AI function stands in for OpenAI and waits a short
time on every call, like a real network request would. The timings are printed so they can
be saved as the "timed test log" evidence (run: python -m pytest tests/test_performance.py -s).
"""
import csv
import json
import time

from csv_handler import load_inventory
from justification import SOURCE_AI, SOURCE_TEMPLATE, justify_many
from recommendation import create_recommendation
from rules_engine import calculate_inventory_metrics

LIMIT_SECONDS = 20
FAKE_AI_DELAY = 0.3  # seconds each fake AI call takes


def write_50_item_csv(path):
    """50 items: 20 low stock, 20 fine, 5 no sales (stock left), 5 no sales and no stock."""
    rows = []
    for i in range(20):
        rows.append([f"Low item {i}", 5 + i, 120 + i * 3, 10.5 if i % 4 else "", 4.2])
    for i in range(20):
        rows.append([f"Fine item {i}", 400 + i, 60 + i, 12.0, 3.1])
    for i in range(5):
        rows.append([f"No sales item {i}", 25 + i, 0, 8.0, 2.0])
    for i in range(5):
        rows.append([f"Empty item {i}", 0, 0, "", 1.5])
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["item_name", "current_stock", "units_sold_30d",
                         "profit_margin", "supplier_cost"])
        writer.writerows(rows)


def fake_ai(instructions, facts_json, timeout):
    """Stands in for OpenAI: waits a bit, then writes a valid justification from the facts."""
    time.sleep(FAKE_AI_DELAY)
    facts = json.loads(facts_json)
    return (f"{facts['item_name']} has {facts['current_stock']} units left. "
            f"At about {facts['average_daily_sales']} sales per day that is "
            f"{facts['days_left']} days of stock. "
            f"The suggested reorder quantity is {facts['reorder_quantity']} units.")


def run_pipeline(csv_path, llm):
    """The same steps main.py runs, without the login, printing or review."""
    inventory = load_inventory(csv_path)
    flagged = []
    for item in inventory:
        if not item["sufficient_data"]:
            continue
        metrics = calculate_inventory_metrics(item)
        if metrics["low_stock"]:
            flagged.append((item, metrics))
    justifications = justify_many(flagged, llm)
    return [create_recommendation(item, metrics, text, source)
            for (item, metrics), (text, source) in zip(flagged, justifications)]


def test_t01_fifty_items_with_ai_within_20_seconds(tmp_path):
    path = tmp_path / "inventory_50.csv"
    write_50_item_csv(path)

    start = time.perf_counter()
    recommendations = run_pipeline(path, fake_ai)
    elapsed = time.perf_counter() - start

    sources = [r["justification_source"] for r in recommendations]
    print(f"\nT-01 with AI: 50 items, {len(recommendations)} recommendations, "
          f"AI={sources.count(SOURCE_AI)}, TEMPLATE={sources.count(SOURCE_TEMPLATE)}, "
          f"{elapsed:.2f} s (limit {LIMIT_SECONDS} s)")

    assert len(recommendations) == 25            # 20 low stock + 5 empty (manager review)
    assert sources.count(SOURCE_AI) == 20        # every low-stock item got an AI explanation
    assert elapsed <= LIMIT_SECONDS


def test_t01_fifty_items_template_only_within_20_seconds(tmp_path):
    path = tmp_path / "inventory_50.csv"
    write_50_item_csv(path)

    start = time.perf_counter()
    recommendations = run_pipeline(path, llm=None)
    elapsed = time.perf_counter() - start

    print(f"\nT-01 template only: {len(recommendations)} recommendations in {elapsed:.3f} s")
    assert len(recommendations) == 25
    assert elapsed <= LIMIT_SECONDS


def test_t01_slow_ai_still_finishes_in_time_with_template(tmp_path):
    """If the AI is too slow, the total time limit stops the waiting and the template is used."""
    path = tmp_path / "inventory_50.csv"
    write_50_item_csv(path)

    def very_slow_ai(instructions, facts_json, timeout):
        time.sleep(3)
        return "never used"

    inventory = load_inventory(path)
    flagged = []
    for item in inventory:
        if item["sufficient_data"]:
            metrics = calculate_inventory_metrics(item)
            if metrics["low_stock"]:
                flagged.append((item, metrics))

    start = time.perf_counter()
    results = justify_many(flagged, very_slow_ai, total_seconds=0.5)
    elapsed = time.perf_counter() - start

    print(f"\nT-01 slow AI: stopped waiting after {elapsed:.2f} s (total limit set to 0.5 s)")
    assert elapsed < 2                           # did not wait the full 3 s per call
    for text, source in results:
        if source is not None:                   # manager-review items have no text
            assert source == SOURCE_TEMPLATE and text