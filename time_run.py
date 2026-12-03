"""Time the full pipeline on one CSV file (no login, no Supabase, no review).

Usage: python time_run.py data\\synthetic_inventory_100.csv
"""
import sys
import time

from csv_handler import load_inventory
from rules_engine import calculate_inventory_metrics
from recommendation import create_recommendation
from justification import justify_many
from llm_client import load_llm

filename = sys.argv[1] if len(sys.argv) > 1 else "data/synthetic_inventory_100.csv"

llm, ai_note = load_llm()
print(ai_note)

start = time.perf_counter()
inventory = load_inventory(filename)
flagged = []
invalid = 0
for item in inventory:
    if not item["sufficient_data"]:
        invalid += 1
        continue
    metrics = calculate_inventory_metrics(item)
    if metrics["low_stock"]:
        flagged.append((item, metrics))

fallback_reasons = []
justifications = justify_many(
    flagged, llm, log=lambda name, why: fallback_reasons.append((name, why))
)
recommendations = [
    create_recommendation(item, metrics, justification, source)
    for (item, metrics), (justification, source) in zip(flagged, justifications)
]
elapsed = time.perf_counter() - start

sources = [r["justification_source"] for r in recommendations if r["justification_source"]]
print(f"File: {filename}")
print(f"Items: {len(inventory)} | Invalid: {invalid} | Flagged: {len(flagged)}")
print(f"Recommendations: {len(recommendations)}")
print(f"Justification sources: AI = {sources.count('AI')} | TEMPLATE = {sources.count('TEMPLATE')}")
print(f"AI fallbacks: {len(fallback_reasons)}")
print(f"Total time: {elapsed:.1f} seconds")