# Validation Evidence (terminal output)

This file holds the terminal output behind the table in the report. The runs were done on 2026-12-03 and 2026-12-04 with `gpt-4.1-mini` on Python 3.13. Parts of the output that repeat are cut and marked `[...]`. Passwords and API keys are never printed by the program.

| #   | Run                                                       | Result                                                                                                                       |
| --- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 1   | `python -m pytest`                                        | 117 passed in 3.43 s                                                                                                         |
| 2   | `demo_inventory.csv`, AI on                               | 13 items, 2 invalid, 5 low-stock, 1 manager review, 6 recommendations. AI = 5, TEMPLATE = 0.                                 |
| 3   | Employee login (the run in row 2)                         | Review denied and logged as `denied`. No supplier cost shown.                                                                |
| 4   | Manager review                                            | 3 approved, 1 rejected, 2 modified, all logged                                                                               |
| 5   | No `OPENAI_API_KEY`                                       | AI off, AI = 0, TEMPLATE = 5                                                                                                 |
| 6   | `synthetic_inventory_100.csv` with OpenAI (`time_run.py`) | 100 items, 30 flagged (25 with explanations, 5 manager review). AI = 25, TEMPLATE = 0, no fallbacks. Total time 7.0 seconds. |
| 7   | Supabase saving (optional)                                | 1 upload, 6 recommendations, 6 review log rows; no `supplier_cost` column                                                    |

## Which run covers which test

| Test | What it checks        | Runs                                                              |
| ---- | --------------------- | ----------------------------------------------------------------- |
| T-01 | 50-item timing        | Run 1 (simulated AI delay), Run 6 (real OpenAI, 100 items, 7.0 s) |
| T-02 | Rules                 | Runs 1, 2                                                         |
| T-03 | Data quality          | Runs 1, 2                                                         |
| T-04 | AI check and template | Runs 1, 2, 5                                                      |
| T-05 | Roles                 | Runs 1, 2 and 3 (employee)                                        |
| T-06 | Review                | Runs 1, 4                                                         |
| T-07 | Zero sales            | Runs 1, 2 (Soccer Ball)                                           |
| T-08 | Invalid data          | Runs 1, 2 (Water Filter, Pens)                                    |
| T-09 | AI timeout            | Runs 1, 5                                                         |

Run 1 is the full pytest suite (117 tests). Runs 2 to 7 are runs of the real program.

## Run 1: tests

```
> python -m pytest
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0
collected 117 items

tests\test_access.py ..............                                     [ 11%]
tests\test_handler.py ..................                                [ 27%]
tests\test_justification.py ..............................              [ 52%]
tests\test_llm_client.py .....                                          [ 57%]
tests\test_performance.py ...                                           [ 59%]
tests\test_recommendation.py .........                                  [ 67%]
tests\test_review.py ....................                               [ 84%]
tests\test_rules.py ........                                            [ 91%]
tests\test_storage.py ..........                                        [100%]

============================= 117 passed in 3.43s =============================
```

## Runs 2 and 3: AI on, logged in as the Inventory Employee

```
> python main.py data\demo_inventory.csv
Username: employee
Password:

Logged in as employee (Inventory Employee)
AI justifications: ON (model gpt-4.1-mini)
Saving to Supabase: ON
Inventory loaded successfully!
Total items: 13

--- INSUFFICIENT DATA ---
Row 13 (demo_inventory.csv): A reliable recommendation cannot be calculated for Water Filter. Current stock cannot be negative.
Row 14 (demo_inventory.csv): A reliable recommendation cannot be calculated for Pens. Invalid units sold.

--- LOW-STOCK DETECTION RESULTS ---

Dish Soap - LOW STOCK
Current stock: 4
Average daily sales: 5.23
Days remaining: 0.76
Recommended reorder: 70

Paper Plates - LOW STOCK
Current stock: 7
Average daily sales: 6.47
Days remaining: 1.08
Recommended reorder: 84

Desk Lamp - LOW STOCK
Current stock: 1
Average daily sales: 1.17
Days remaining: 0.86
Recommended reorder: 16

Laundry Detergent - LOW STOCK
Current stock: 3
Average daily sales: 1.6
Days remaining: 1.88
Recommended reorder: 20

Cereal - LOW STOCK
Current stock: 7
Average daily sales: 7.1
Days remaining: 0.99
Recommended reorder: 93

Soccer Ball - MANAGER REVIEW REQUIRED

--- INVENTORY SUMMARY ---
Total items: 13
Successfully processed: 11
Invalid items: 2
Low-stock items: 5
Manager review required: 1

--- RECOMMENDATION SUMMARY ---
Total recommendations: 6
Dish Soap | Type: reorder | Quantity: 70 | Status: pending review
    AI: Dish Soap has approximately 0.76 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity to cover the next 14 days of sales is 70 units. This recommendation is based on current stock and average daily sales data.
Paper Plates | Type: reorder | Quantity: 84 | Status: pending review
    AI: The Paper Plates have approximately 1.08 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 84 units to reach the target cover of 14 days. This recommendation is based on current stock and average daily sales data.
Desk Lamp | Type: reorder | Quantity: 16 | Status: pending review
    AI: The Desk Lamp has only 0.86 days of stock left, which is below the low stock threshold of 7 days. The recommended reorder quantity is 16 units to reach the target cover of 14 days. This recommendation is based on current stock levels and average daily sales.
Laundry Detergent | Type: reorder | Quantity: 20 | Status: pending review
    AI: Laundry Detergent has approximately 1.88 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 20 units to cover the target period of 14 days. This recommendation is based on stock and sales data only, as profit margin information is not available.
Cereal | Type: reorder | Quantity: 93 | Status: pending review
    AI: The item Cereal has approximately 1 day of stock left, which is below the low stock threshold of 7 days. The recommended reorder quantity to cover the next 14 days is 93 units. This suggestion is based on current stock and average daily sales data.
Soccer Ball | Type: manager review | Quantity: None | Status: pending review

Justification sources: AI = 5 | TEMPLATE = 0

Access denied: the Inventory Employee role cannot review recommendations. Ask the Store Manager to review these recommendations.

--- ACCESS LOG ---
2026-12-04T21:47:47 | employee (Inventory Employee) | upload | allowed
2026-12-04T21:47:51 | employee (Inventory Employee) | view | allowed
2026-12-04T21:47:51 | employee (Inventory Employee) | review recommendations | denied
```

The employee output has no "Supplier cost (confidential)" lines.

## Run 4: Store Manager review (AI on, Supabase on)

```
> python main.py data\demo_inventory.csv
Username: manager
Password:

Logged in as manager (Store Manager)
AI justifications: ON (model gpt-4.1-mini)
Saving to Supabase: ON
Inventory loaded successfully!
Total items: 13

--- INSUFFICIENT DATA ---
Row 13 (demo_inventory.csv): A reliable recommendation cannot be calculated for Water Filter. Current stock cannot be negative.
Row 14 (demo_inventory.csv): A reliable recommendation cannot be calculated for Pens. Invalid units sold.

--- LOW-STOCK DETECTION RESULTS ---

Dish Soap - LOW STOCK
Current stock: 4
Average daily sales: 5.23
Days remaining: 0.76
Recommended reorder: 70
Supplier cost (confidential): 108.11

Paper Plates - LOW STOCK
Current stock: 7
Average daily sales: 6.47
Days remaining: 1.08
Recommended reorder: 84
Supplier cost (confidential): 143.14

Desk Lamp - LOW STOCK
Current stock: 1
Average daily sales: 1.17
Days remaining: 0.86
Recommended reorder: 16
Supplier cost (confidential): 84.84

Laundry Detergent - LOW STOCK
Current stock: 3
Average daily sales: 1.6
Days remaining: 1.88
Recommended reorder: 20
Supplier cost (confidential): 48.34

Cereal - LOW STOCK
Current stock: 7
Average daily sales: 7.1
Days remaining: 0.99
Recommended reorder: 93
Supplier cost (confidential): 132.99

Soccer Ball - MANAGER REVIEW REQUIRED

--- INVENTORY SUMMARY ---
Total items: 13
Successfully processed: 11
Invalid items: 2
Low-stock items: 5
Manager review required: 1

--- RECOMMENDATION SUMMARY ---
Total recommendations: 6
Dish Soap | Type: reorder | Quantity: 70 | Status: pending review
    AI: The Dish Soap currently has approximately 0.76 days of stock left, which is below the low stock threshold of 7 days. It is recommended to reorder 70 units to maintain a target cover of 14 days. This suggestion is based on current stock levels and average daily sales.
Paper Plates | Type: reorder | Quantity: 84 | Status: pending review
    AI: The Paper Plates inventory will last approximately 1.08 days based on current sales. Since this is below the 7-day low stock threshold, a reorder quantity of 84 units is recommended to reach the 14-day target coverage.
Desk Lamp | Type: reorder | Quantity: 16 | Status: pending review
    AI: The Desk Lamp currently has 0.86 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 16 units to reach the target coverage of 14 days. This recommendation is based on current stock and average daily sales data.
Laundry Detergent | Type: reorder | Quantity: 20 | Status: pending review
    AI: The Laundry Detergent currently has 1.88 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 20 units to cover the target of 14 days. This recommendation is based on stock and sales data only, as the profit margin information is missing.
Cereal | Type: reorder | Quantity: 93 | Status: pending review
    AI: The current stock of Cereal is estimated to last for approximately 0.99 days, which is below the low stock threshold of 7 days. The recommended reorder quantity to cover the target of 14 days of sales is 93 units. This suggestion is based on current stock and average daily sales data.
Soccer Ball | Type: manager review | Quantity: None | Status: pending review

Justification sources: AI = 5 | TEMPLATE = 0

Start the Store Manager review now? (y/n) y

=== STORE MANAGER REVIEW: 6 pending ===
The system only records your decision. It never places an order.

----------------------------------------
Dish Soap  (reorder)
  Source: demo_inventory.csv, row 2  | upload c329d729 on 2026-12-04
  Current stock: 4  | Days left: 0.76
  Suggested reorder: 70
  AI: The Dish Soap currently has approximately 0.76 days of stock left, which is below the low stock threshold of 7 days. It is recommended to reorder 70 units to maintain a target cover of 14 days. This suggestion is based on current stock levels and average daily sales.
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > a
  Recorded: approved

----------------------------------------
Paper Plates  (reorder)
  Source: demo_inventory.csv, row 3  | upload c329d729 on 2026-12-04
  Current stock: 7  | Days left: 1.08
  Suggested reorder: 84
  AI: The Paper Plates inventory will last approximately 1.08 days based on current sales. Since this is below the 7-day low stock threshold, a reorder quantity of 84 units is recommended to reach the 14-day target coverage.
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > a
  Recorded: approved

----------------------------------------
Desk Lamp  (reorder)
  Source: demo_inventory.csv, row 4  | upload c329d729 on 2026-12-04
  Current stock: 1  | Days left: 0.86
  Suggested reorder: 16
  AI: The Desk Lamp currently has 0.86 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 16 units to reach the target coverage of 14 days. This recommendation is based on current stock and average daily sales data.
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > m
  New quantity: 36
  Reason (required): need more lamps to sell
  Recorded: modified

----------------------------------------
Laundry Detergent  (reorder)
  Source: demo_inventory.csv, row 5  | upload c329d729 on 2026-12-04
  Current stock: 3  | Days left: 1.88
  Suggested reorder: 20
  Missing data: profit_margin
  AI: The Laundry Detergent currently has 1.88 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 20 units to cover the target of 14 days. This recommendation is based on stock and sales data only, as the profit margin information is missing.
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > r
  Reason (optional): do not need more for the week
  Recorded: rejected

----------------------------------------
Cereal  (reorder)
  Source: demo_inventory.csv, row 6  | upload c329d729 on 2026-12-04
  Current stock: 7  | Days left: 0.99
  Suggested reorder: 93
  AI: The current stock of Cereal is estimated to last for approximately 0.99 days, which is below the low stock threshold of 7 days. The recommended reorder quantity to cover the target of 14 days of sales is 93 units. This suggestion is based on current stock and average daily sales data.
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > a
  Recorded: approved

----------------------------------------
Soccer Ball  (manager review)
  Source: demo_inventory.csv, row 11  | upload c329d729 on 2026-12-04
  Current stock: 0  | Days left: None
  Suggested reorder: None
  No suggested quantity: the manager must set one (Modify).
  [a]pprove  [m]odify  [r]eject  [s]kip  [q]uit > m
  New quantity: 30
  Reason (required): there are no products left so we need more as soon as possible
  Recorded: modified

--- REVIEW SUMMARY ---
pending review: 0
approved: 3
rejected: 1
modified: 2

--- REVIEW LOG ---
2026-12-04T21:40:53 | manager | Dish Soap | approve | pending review -> approved
2026-12-04T21:40:54 | manager | Paper Plates | approve | pending review -> approved
2026-12-04T21:41:17 | manager | Desk Lamp | modify -> 36 | pending review -> modified | reason: need more lamps to sell
2026-12-04T21:41:35 | manager | Laundry Detergent | reject | pending review -> rejected | reason: do not need more for the week
2026-12-04T21:41:42 | manager | Cereal | approve | pending review -> approved
2026-12-04T21:42:09 | manager | Soccer Ball | modify -> 30 | pending review -> modified | reason: there are no products left so we need more as soon as possible
Final quantity for Dish Soap: 70 (the manager places any order outside this system)
Final quantity for Paper Plates: 84 (the manager places any order outside this system)
Final quantity for Desk Lamp: 36 (the manager places any order outside this system)
Final quantity for Cereal: 93 (the manager places any order outside this system)
Final quantity for Soccer Ball: 30 (the manager places any order outside this system)

--- ACCESS LOG ---
2026-12-04T21:40:45 | manager (Store Manager) | upload | allowed
2026-12-04T21:40:49 | manager (Store Manager) | view | allowed
2026-12-04T21:40:49 | manager (Store Manager) | review recommendations | allowed
```

The manager output above shows the "Supplier cost (confidential)" lines. The employee in runs 2 and 3 does not.

## Run 5: no API key, logged in as the Store Manager

```
> Rename-Item .env .env.bak
> python main.py data\demo_inventory.csv
Username: manager
Password:

Logged in as manager (Store Manager)
AI justifications: OFF (OPENAI_API_KEY is not set), using the template
Saving to Supabase: OFF (SUPABASE_URL / SUPABASE_KEY not set)
Inventory loaded successfully!
Total items: 13

--- INSUFFICIENT DATA ---
Row 13 (demo_inventory.csv): A reliable recommendation cannot be calculated for Water Filter. Current stock cannot be negative.
Row 14 (demo_inventory.csv): A reliable recommendation cannot be calculated for Pens. Invalid units sold.

--- LOW-STOCK DETECTION RESULTS ---

Dish Soap - LOW STOCK
Current stock: 4
Average daily sales: 5.23
Days remaining: 0.76
Recommended reorder: 70
Supplier cost (confidential): 108.11

Paper Plates - LOW STOCK
Current stock: 7
Average daily sales: 6.47
Days remaining: 1.08
Recommended reorder: 84
Supplier cost (confidential): 143.14

Desk Lamp - LOW STOCK
Current stock: 1
Average daily sales: 1.17
Days remaining: 0.86
Recommended reorder: 16
Supplier cost (confidential): 84.84

Laundry Detergent - LOW STOCK
Current stock: 3
Average daily sales: 1.6
Days remaining: 1.88
Recommended reorder: 20
Supplier cost (confidential): 48.34

Cereal - LOW STOCK
Current stock: 7
Average daily sales: 7.1
Days remaining: 0.99
Recommended reorder: 93
Supplier cost (confidential): 132.99

Soccer Ball - MANAGER REVIEW REQUIRED

--- INVENTORY SUMMARY ---
Total items: 13
Successfully processed: 11
Invalid items: 2
Low-stock items: 5
Manager review required: 1

--- RECOMMENDATION SUMMARY ---
Total recommendations: 6
Dish Soap | Type: reorder | Quantity: 70 | Status: pending review
    TEMPLATE: Dish Soap has 4 units left and sells about 5.23 per day, so about 0.76 days of stock remain. A reorder of 70 units would cover about 14 days.
Paper Plates | Type: reorder | Quantity: 84 | Status: pending review
    TEMPLATE: Paper Plates has 7 units left and sells about 6.47 per day, so about 1.08 days of stock remain. A reorder of 84 units would cover about 14 days.
Desk Lamp | Type: reorder | Quantity: 16 | Status: pending review
    TEMPLATE: Desk Lamp has 1 units left and sells about 1.17 per day, so about 0.86 days of stock remain. A reorder of 16 units would cover about 14 days.
Laundry Detergent | Type: reorder | Quantity: 20 | Status: pending review
    TEMPLATE: Laundry Detergent has 3 units left and sells about 1.6 per day, so about 1.88 days of stock remain. A reorder of 20 units would cover about 14 days. Profit data was not provided.
Cereal | Type: reorder | Quantity: 93 | Status: pending review
    TEMPLATE: Cereal has 7 units left and sells about 7.1 per day, so about 0.99 days of stock remain. A reorder of 93 units would cover about 14 days.
Soccer Ball | Type: manager review | Quantity: None | Status: pending review

Justification sources: AI = 0 | TEMPLATE = 5

Start the Store Manager review now? (y/n) n

--- ACCESS LOG ---
2026-12-04T21:51:01 | manager (Store Manager) | upload | allowed
2026-12-04T21:51:01 | manager (Store Manager) | view | allowed
2026-12-04T21:51:01 | manager (Store Manager) | review recommendations | allowed
> Rename-Item .env.bak .env
```

## Run 6: 100-item file

`time_run.py` runs the same pipeline as `main.py` (rules, AI, recommendations) with a timer, but with no login, no Supabase saving, and no review. The 5 manager-review items among the 30 flagged get no explanation, so AI + TEMPLATE = 25.

```
> python time_run.py data\synthetic_inventory_100.csv
AI justifications: ON (model gpt-4.1-mini)
File: data\synthetic_inventory_100.csv
Items: 100 | Invalid: 0 | Flagged: 30
Recommendations: 30
Justification sources: AI = 25 | TEMPLATE = 0
AI fallbacks: 0
Total time: 7.0 seconds
```

This was one run. The time depends on the network and the OpenAI response speed, so it can vary.

## Run 7: Supabase

After the manager review in Run 4, the three tables held 1 upload row (`c329d729`), 6 recommendation rows, and 6 review log rows. Screenshots:

**uploads**

![uploads table](supabase-uploads.png)

**recommendations**

![recommendations table](supabase-recommendations.png)

**review_log**

![review_log table](supabase-review-log.png)

Column check (SQL query on `information_schema.columns`):

```
recommendations: id, upload_id, item_name, current_stock, average_daily_sales, days_left, profit_margin, recommendation_type, original_quantity, modified_quantity, justification, justification_source, missing_fields, status, review_reason, source_filename, source_row, upload_date, created_at
review_log: id, recommendation_id, item_name, action, old_status, new_status, original_quantity, new_quantity, reason, reviewer, timestamp
uploads: upload_id, source_filename, upload_date, uploaded_by, total_items, flagged_items, created_at
```

No table has a `supplier_cost` column.
