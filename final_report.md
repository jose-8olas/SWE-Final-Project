# Low-Stock Detection Pipeline

**Date:** 12/1/2026 | **Author:** Jose Olascoaga (jolascoaga2022@fau.edu) | **Course:** CEN 5035-042 Principles of Software Engineering

**Assignment:** Final Project — Updated Solution Design Report (originally Assignment 2)

**GitHub:** [add link] | **Demo video:** [add link]

Note: This report updates Assignments 1 and 2 to match the prototype I built. Sections 1–5 are mostly unchanged, Sections 6–8 show where the implementation differs from my design, and Sections 9–12 are new.

---

## 1. Executive Summary

Stores check inventory by hand, which is inconsistent. Fast-selling items can go unnoticed for days, causing stockouts, lost sales, and customers going to competitors. I built the Low-Stock Detection Pipeline, a prototype that analyzes uploaded inventory data, flags items that are running low, and suggests a reorder quantity with a short explanation. A fixed stock threshold is not enough, because two products with the same stock can have very different urgency, so the system flags by **days of stock left** (stock ÷ average daily sales).

**Approach:** Rules calculate, AI explains, a human approves. The Rules Engine decides the flag and quantity. OpenAI writes the explanation from the calculated facts, with a template as fallback. The Store Manager approves, rejects, or modifies every recommendation, and the system never places orders.

**Architecture:** Decision Intelligence (Guide to Canonical Architectures), with some Data Intelligence elements. **Scope:** manual CSV upload; ordering, supplier integration, and live POS syncing are out of scope. **Result:** the prototype runs end to end and was tested with synthetic data only (Sections 8 and 11).

---

## 2. Problem Scenario

Authorized Inventory Employees check inventory records and decide what to flag for reorder. Because this depends on staff remembering to check, low items can go unnoticed for days, and customers who cannot buy an item may buy it elsewhere. A fixed threshold does not show urgency: 10 units of a slow seller may last weeks, while 10 units of a fast seller may be gone in a day. A useful condition compares stock with sales velocity. Retail audits are recurring (daily or weekly gap scans, weekly or monthly cycle counts), which may not continuously evaluate fast-moving products (Glock et al., 2025).

The pipeline flags items from stock relative to sales velocity and generates a recommendation with a justification. The Store Manager reviews every recommendation and is the only one who may act on it, so purchasing decisions stay with a person who can weigh promotions, delays, or seasonal demand.

| Role                              | Relationship to the System                          |
| --------------------------------- | --------------------------------------------------- |
| **Authorized Inventory Employee** | Uploads inventory data                              |
| **Low-Stock Detection Pipeline**  | Flags low-stock items and generates recommendations |
| **Store Manager**                 | Approves, rejects, or modifies recommendations      |
| **Customers**                     | Affected when products run out                      |

### 2.1 Proof of Demand

**Who cares?** The users this system is for are Store Managers and Authorized Inventory Employees at small-to-midsize stores and warehouses that still check inventory by hand. I talked about the problem with my cousin, who has worked in retail at a local store, and with my uncle, who works at a supermarket. My uncle described inventory tracking as a big responsibility. Employees have to keep watching product availability and stock levels, and stock checks happen once a week. He said items can sell out quickly around holidays and promotions, when customers buy more, so some products get missed between checks. He also said the store's system sometimes shows an item as in stock when none is left on the shelf. For a manager, a missed reorder means lost sales and responsibility for what is available on the sales floor. Less manual monitoring of low-stock items could save managers time and help prevent lost profit.

**Evidence and its limits:** I did not contact a major retailer or any other organization, so the conversations with my cousin and uncle are informal evidence based on their experience. They pointed me to three problems: stock has to be watched against demand, items can run out when demand is high, and inventory records may not match real stock. Public sources describe the same problems. The National Retail Federation reports that retailers keep struggling with shortages and stockouts, which lead to lost sales, frustrated customers, and lower efficiency (Nichols, 2024). IBM adds that holiday demand makes this worse, because inaccurate inventory data can leave products unavailable, cancel orders, and cost sales (Saha & Sethiya, 2024).

Together, these sources show that the problem is real. They do not show that this pipeline works for a target retailer. I built and tested the prototype with synthetic data only. Feedback from real retail users is future work.

---

## 3. Scenario Reference Diagram

### 3.1 Current Workflow

<div align="center">
<div style="max-width: 300px; margin: 0 auto;">

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 10, 'rankSpacing': 18, 'curve': 'basis'}, 'themeVariables': {'fontSize': '10px'}}}%%
flowchart TD
    A["Authorized Inventory Employee"] --> B["Periodically checks inventory records"]
    B --> C{"Item looks low?"}
    C -- Yes --> D["Flags item for reorder"]
    C -- "No / missed" --> E["Fast-selling item goes unnoticed"]
    E --> F["Stockout: lost sales"]
    D --> G["Store Manager decides whether to order"]

    style A fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style B fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style C fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    style D fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style E fill:#FCEBEB,stroke:#A32D2D,color:#501313
    style F fill:#FCEBEB,stroke:#A32D2D,color:#501313
    style G fill:#EEEDFE,stroke:#534AB7,color:#26215C
```

</div>
</div>

Checks depend on staff remembering to review records, so fast-moving items can be missed between checks.

### 3.2 Proposed Workflow

<div align="center">
<div style="max-width: 350px; margin: 0 auto;">

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 10, 'rankSpacing': 18, 'curve': 'basis'}, 'themeVariables': {'fontSize': '10px'}}}%%
flowchart TD
    A["Authorized Inventory Employee"] --> B["Upload inventory CSV"]
    B --> C["Pipeline"]
    C --> D["Analyze available data"]
    D --> E{"Meets low-stock condition?"}
    E -- No --> F["No action needed"]
    E -- Yes --> G["Recommendation generated"]
    G --> H["Store Manager review"]
    H --> I["Approve, reject, or modify"]
    I --> J["Store Manager decides whether to place order"]

    style A fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style B fill:#E6F1FB,stroke:#185FA5,color:#042C53
    style C fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style D fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style E fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    style F fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    style G fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style H fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style I fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style J fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
```

</div>
</div>

_Legend: blue/purple = human roles, teal = AI system processing, gray = decision/endpoint._

---

## 4. Functional Requirements

| ID    | Priority | Requirement                                                                                                                                                                                  | Expected evidence                                                   |
| ----- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| FR-01 | High     | An Authorized Inventory Employee or Store Manager can upload inventory data as CSV (PDF is out of scope).                                                                                    | A 50-row file loads with all rows parsed.                           |
| FR-02 | High     | The system analyzes stock, units sold in 30 days, and profit margin when available.                                                                                                          | Output matches the uploaded values.                                 |
| FR-03 | High     | The Rules Engine flags items with 7 or fewer days of stock left (stock ÷ average daily sales over 30 days). Profit is displayed only.                                                        | A fast and a slow seller with the same stock get different results. |
| FR-04 | High     | Each flagged item gets a reorder recommendation.                                                                                                                                             | Every flagged item has a recommendation.                            |
| FR-05 | High     | An AI model writes a 2–5 sentence justification citing the calculated data, or a predefined template is used if the AI fails validation or times out.                                        | Each recommendation has a supporting reason.                        |
| FR-06 | High     | The Store Manager can approve, reject, or modify each recommendation before any action is taken.                                                                                             | Statuses are saved correctly after each decision.                   |
| FR-07 | Medium   | Missing fields are noted. Missing optional data (profit) still gives a recommendation. Missing or invalid name, stock, or sales gives an insufficient-data message and no AI recommendation. | Both cases behave as described.                                     |
| FR-08 | High     | Reorder quantity is max(0, average daily sales × 14 − current stock), rounded up. Zero sales and zero stock goes to the Store Manager with no quantity.                                      | Quantities match the formula (13.33 rounds up to 14).               |

## 5. Non-Functional Requirements

| ID     | Priority | Category        | Requirement                                                                                                    |
| ------ | -------- | --------------- | -------------------------------------------------------------------------------------------------------------- |
| NFR-01 | Medium   | Response time   | For a CSV of up to 50 items, all recommendations are generated within 20 seconds of upload (timed test).       |
| NFR-02 | High     | Security        | Role-based authentication; only Store Manager and Authorized Inventory Employee roles may upload or view data. |
| NFR-03 | High     | Data quality    | Recommendations based on incomplete data are marked and the missing fields are shown.                          |
| NFR-04 | High     | Human authority | The system never places, transmits, or finalizes an order. Store Manager approval is required.                 |
| NFR-05 | Medium   | Readability     | Each recommendation shows item name, current stock, reorder quantity, and a 2–5 sentence justification.        |
| NFR-06 | Medium   | Review status   | Each recommendation has exactly one status: approved, pending review, rejected, or modified.                   |
| NFR-07 | High     | Traceability    | Each recommendation references its uploaded file name and row.                                                 |
| NFR-08 | Medium   | Privacy         | Supplier cost and other confidential fields are hidden from users without Store Manager access.                |

## 6. Solution Architecture

### 6.1 Overview

The pipeline uses Decision Intelligence with some Data Intelligence elements (CSV input). It has three parts:

1. **Rules Engine:** calculates daily sales, days of stock, the low-stock flag, and the reorder quantity. Only these rules decide the numbers.
2. **AI explanation:** OpenAI (`gpt-4.1-mini`, set in `.env`) writes a 2–5 sentence explanation for each flagged item from the calculated facts. Calls run in parallel within a 15-second limit and every answer is checked. A template is used if a call fails, is too slow, or fails the check.
3. **Review:** the Store Manager approves, rejects, or modifies each recommendation, and every decision goes in a review log. The system never places orders.

A login with two roles controls access, and every permission check goes in an access log. Saving results to Supabase is an optional extra, off unless configured.

<img src="figure-6-1-architecture.png" alt="Figure 6.1 Solution Architecture" width="500">

**Figure 6.1:** Solution architecture of the implemented prototype. Numbered boxes are components, purple boxes are people, dashed boxes are external, and the orange path handles insufficient-data items. The Store Manager may also upload CSV files (not drawn).

### 6.2 How It Works

1. The user logs in
2. The user generates a CSV and it is uploaded.
3. The Rules Engine calculates daily sales, days of stock, and reorder quantity. Items with 7 or fewer days are flagged. Rows with missing required data get an insufficient-data message and skip the AI.
4. Flagged items go to the AI in parallel. Each answer is checked, and failed, slow, or invalid answers use the template. The source (AI or template) is saved.
5. Each recommendation is saved as **Pending review** with its file name, row, and upload ID.
6. The Store Manager approves, rejects, or modifies it (a modification needs a reason). Every decision is logged and will be reflected in Supabase if connected to Supabase.

### 6.3 Components

| #   | Component                  | Purpose                                               | Module                              |
| --- | -------------------------- | ----------------------------------------------------- | ----------------------------------- |
| 1   | Upload & Intake            | Read the CSV, record data problems, keep rows         | `csv_handler.py`, `main.py`         |
| 2   | Rules Engine               | Stock days, low-stock flag, reorder quantity          | `rules_engine.py`                   |
| 3   | AI Justification and Check | Explanation from facts, validation, template fallback | `justification.py`, `llm_client.py` |
| 4   | Recommendations            | Create recommendations and track status               | `recommendation.py`                 |
| 5   | Review Workbench           | Manager decisions and review log                      | `review.py`, `review_cli.py`        |
| 6   | Access Control             | Login, roles, permission checks, access log           | `access.py`                         |
| 7   | Storage (optional)         | Save to Supabase                                      | `storage.py`, `schema.sql`          |

### 6.4 Controls

| Control                  | Purpose                                                                                                                                   |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Roles and access log     | Restrict actions by role; log every check. Supplier cost is hidden from employees and never sent to the AI or saved                       |
| Data validation          | Report missing or invalid data; never guess values                                                                                        |
| Rules control numbers    | Only the rules flag items or set quantities                                                                                               |
| AI limits and validation | Fixed instructions kept separate from item data; 5 s per call, 15 s total; 2–5 sentences, only supplied numbers, no ordering instructions |
| Human decision           | Manager review required; decided items locked; no function for placing orders                                                             |
| Secrets                  | API key stays in `.env`; errors show only the error type                                                                                  |

### 6.5 Alternatives Considered

| Alternative                         | Reason Not Chosen                                                                                                                                                            |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fixed stock-count alert             | Ignores how quickly an item sells                                                                                                                                            |
| Automated ordering                  | Removes the required Store Manager decision                                                                                                                                  |
| AI decides everything               | Numbers become less predictable and harder to validate                                                                                                                       |
| One AI call at a time               | Tried first; only 9 to 12 of 25 items got AI text within 15 seconds. Parallel calls fixed it.                                                                                |
| Database (SQLite) as the main store | Rejected in Assignment 2 to stay simple. Supabase saving is an optional extra; the program works without it.                                                                 |
| Existing inventory/POS alerts       | May already support reorder levels and sales trends. This prototype combines sales-velocity rules, traceable recommendations, AI explanations, and mandatory manager review. |

**What makes this different:** A fixed alert treats a fast and a slow seller with the same stock alike. This pipeline flags by days of stock left. Existing software can also use sales trends (Blue Link ERP, n.d.), so the difference is the combination: rules calculate, AI only explains, every recommendation traces to a file and row, and the Store Manager decides.

**Why AI:** The rules do the calculating. The AI only makes each result easier to read. In my demo run, all 5 explanations came from the AI (AI = 5, TEMPLATE = 0). Whether the AI text is clearer than the template for real Store Managers is untested.

**Example (illustrative item):** AA Batteries 4-pack, stock 10, 90 sold in 30 days, 3.3 days left, reorder 32.

- _Template:_ "AA Batteries 4-pack has 10 units left and sells about 3.0 per day, so about 3.3 days of stock remain. A reorder of 32 units would cover about 14 days."
- _AI:_ "AA Batteries 4-pack is close to running out: only 10 units remain, and it has been selling about 3.0 units per day, which leaves roughly 3.3 days of stock. That is well under the 7-day threshold, so this item was flagged. A reorder of 32 units would bring coverage to about 14 days. Profit margin was not included, so this is based on stock and sales data only."

I generated this AI text with Claude on 2026-10-05, before the prototype existed. Real OpenAI outputs are in Section 11.

## 7. Solution Design

### 7.1 Interfaces

| ID   | Planned function         | Implemented as                                                     |
| ---- | ------------------------ | ------------------------------------------------------------------ |
| I-01 | `upload_inventory_file`  | `load_inventory`, after `require(user, "upload")`                  |
| I-02 | `store_uploaded_rows`    | No separate function; `load_inventory` returns rows kept in memory |
| I-03 | `get_item_rows`          | `filter_item` (hides supplier cost from employees)                 |
| I-04 | `request_justification`  | `justify_many`, `build_facts`                                      |
| I-05 | `generate_text`          | `make_openai_llm`, `load_llm`                                      |
| I-06 | `check_justification`    | `check_justification`                                              |
| I-07 | `create_recommendation`  | `create_recommendation`                                            |
| I-08 | `list_recommendations`   | `run_review_session`, `show_review_summary`                        |
| I-09 | `submit_review_decision` | `review_recommendation`                                            |
| I-10 | `authorize`              | `can`, `require`                                                   |
| I-11 | `send_insufficient_item` | No separate function; `main.py` prints the message and skips AI    |

The Rules Engine is `calculate_inventory_metrics`. Optional saving uses `save_upload`, `save_recommendations`, and `save_review`.

### 7.2 Processing Rules

| Rule              | Definition                                                                                            |
| ----------------- | ----------------------------------------------------------------------------------------------------- |
| Daily sales       | `units_sold_30d / 30`                                                                                 |
| Days of stock     | `current_stock / average_daily_sales`                                                                 |
| Low-stock         | Flag when `days_left <= 7`                                                                            |
| Reorder quantity  | `ceil(max(0, average_daily_sales * 14 - current_stock))`                                              |
| Zero sales        | With stock: not flagged. With zero stock: flagged for manager review, no quantity, no AI or template. |
| Insufficient data | Missing or invalid name, stock, or sales: reported and skipped                                        |
| Profit            | Display only                                                                                          |

Required CSV fields: `item_name`, `current_stock`, `units_sold_30d`. Optional: profit and supplier cost. Example: 10 units with 90 sold gives 3.3 days left, flagged, reorder 32; 10 units with 6 sold gives 50 days, not flagged. The pipeline assumes delivery in 7 days or less and does not track supplier lead times, so the manager adjusts quantities. The 7-day and 14-day values are prototype parameters tested only on synthetic data.

### 7.3 Data and Review Rules

- Only calculated facts for flagged items go to the AI. Raw rows and supplier cost are never sent.
- AI text must be 2–5 sentences, use only supplied numbers, state the days left and reorder quantity, and not tell the reader to order. Otherwise the template is used. Each recommendation records AI or TEMPLATE.
- A modification needs a reason and a whole-number quantity of at least 1. The original quantity and justification are kept. Decided recommendations are locked.
- The system has no ordering function.
- Roles: employees can upload and view; managers can also review and see supplier cost. Permissions are checked before protected actions and logged.

**Fallback template:** "{item} has {stock} units left and sells about {avg} per day, so about {days} days of stock remain. A reorder of {qty} units would cover about 14 days." **Insufficient data:** "A reliable recommendation cannot be calculated for {item}." plus the problems found.

### 7.4 Error Handling

| Problem                                 | Response                                                        |
| --------------------------------------- | --------------------------------------------------------------- |
| Invalid or unreadable CSV               | Report that no usable data was found                            |
| Missing or invalid required value       | Insufficient-data message; skip the AI                          |
| AI error, timeout, or invalid text      | Use the template for that item                                  |
| Missing OpenAI key                      | Run without AI; all items use the template and the user is told |
| Unauthorized action                     | Deny, show a message, and log it                                |
| Already-decided item, or invalid modify | Reject the action                                               |
| Three failed logins                     | Stop the program                                                |
| Supabase save fails or is not set up    | Keep results in memory, print only the error type, carry on     |

### 7.5 Information Flow

CSV → inventory row → Rules Engine → flag + quantity → AI explanation or template → recommendation → Store Manager decision → review log. In the code these are plain Python dictionaries. Statuses are Pending Review, Approved, Rejected, and Modified.

## 8. Implementation Guidelines

**Scope:** Python + CSV, OpenAI, a login with two fixed demo accounts, and optional Supabase saving. **Out of scope:** PDF upload, outside integrations, automated ordering, export, real account management.

**Order:** The non-AI part was built and tested first: CSV intake, Rules Engine, recommendations, access control, manager review, then AI integration, then full timing and validation tests.

### 8.1 Tests

Tests use pytest (`python -m pytest`); [N] pass. AI tests use a fake AI function, so they need no key or internet.

| Test               | Expected Result                                                                     | Test file                                        |
| ------------------ | ----------------------------------------------------------------------------------- | ------------------------------------------------ |
| T-01: 50-item test | All recommendations for a 50-item CSV within 20 seconds                             | `test_performance.py` (simulated AI delay)       |
| T-02: Rules        | Correct stock days, flags, and quantities                                           | `test_rules_engine.py`                           |
| T-03: Data quality | Missing data follows the insufficient-data rules                                    | `test_csv_handler.py`                            |
| T-04: AI           | Invalid or slow AI responses use the template                                       | `test_justification.py`, `test_llm_client.py`    |
| T-05: Roles        | Users do only permitted actions and see permitted data                              | `test_access.py`                                 |
| T-06: Review       | Approve, reject, and modify work and are logged                                     | `test_review.py`                                 |
| T-07: Zero sales   | Zero sales with stock is not flagged; zero sales and zero stock goes to the manager | `test_rules_engine.py`, `test_recommendation.py` |
| T-08: Invalid data | Negative or invalid values are marked invalid; no recommendation is made            | `test_csv_handler.py`                            |
| T-09: AI timeout   | When the AI is too slow, the template is used                                       | `test_justification.py`, `test_performance.py`   |

`test_storage.py` covers the optional Supabase saving with a fake client.

### 8.2 Requirement Traceability

| Req    | Components                                        | Interfaces             | Tests      |
| ------ | ------------------------------------------------- | ---------------------- | ---------- |
| FR-01  | Upload & Intake, Access Control                   | I-01, I-02, I-10       | T-01, T-03 |
| FR-02  | Upload & Intake, Rules Engine                     | I-03                   | T-01, T-02 |
| FR-03  | Rules Engine                                      | I-03                   | T-02       |
| FR-04  | Rules Engine, Recommendations                     | I-03, I-07             | T-02       |
| FR-05  | AI Justification and Check                        | I-04, I-05, I-06       | T-04       |
| FR-06  | Recommendations, Review Workbench, Access Control | I-08, I-09             | T-06       |
| FR-07  | Upload & Intake, Rules Engine, AI Check           | I-02, I-11             | T-03       |
| FR-08  | Rules Engine                                      | I-03                   | T-02       |
| NFR-01 | Intake, Rules, AI, Recommendations                | I-01, I-04, I-05, I-07 | T-01, T-04 |
| NFR-02 | Access Control                                    | I-10                   | T-05       |
| NFR-03 | Rules Engine, AI Check                            | I-06, I-11             | T-03       |
| NFR-04 | Review Workbench                                  | I-09                   | T-06       |
| NFR-05 | AI Check, Review Workbench                        | I-08                   | T-01, T-04 |
| NFR-06 | Recommendations                                   | I-07, I-09             | T-06       |
| NFR-07 | Upload & Intake, Recommendations                  | I-02, I-07             | T-01, T-06 |
| NFR-08 | Review Workbench, Access Control                  | I-08                   | T-05       |

### 8.3 Changes and Risks

**Changes from Assignment 1:** CSV-only input; a 7-day low-stock rule (makes FR-03 testable); profit is display-only; insufficient-data handling; a defined reorder formula; a 50-item/20-second timing test; the Store Manager can also upload. Changes from Assignment 2 are in Section 9.

| Risk                                     | Mitigation                                            |
| ---------------------------------------- | ----------------------------------------------------- |
| Stock records are outdated or inaccurate | Upload date shown; manager verifies before ordering   |
| Supplier lead time is longer than 7 days | Assumption documented; manager can adjust with Modify |
| AI explanation is wrong or unclear       | Validation check; template fallback                   |

**Open questions (still open):** Do real lead times fit the 7-day rule? How often would staff upload data? Do Store Managers find AI explanations clearer than the template? I only used synthetic data, so none is answered.

## 9. Planned vs. Implemented

| Area            | Planned in Assignment 2                    | Implemented                                                                                          | Difference                      |
| --------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------- | ------------------------------- |
| Input and rules | CSV validation, 7-day flag, 14-day reorder | `load_inventory`, `calculate_inventory_metrics`                                                      | As planned                      |
| AI              | LLM to be chosen; one call per item        | OpenAI; parallel calls (8 at a time) within the same limits; stricter check; AI or TEMPLATE recorded | Provider chosen; parallel calls |
| Manager review  | Approve, reject, modify with a reason      | Same; decided items locked; quantity validated                                                       | Added lock and quantity check   |
| Access control  | Two roles, supplier cost hidden            | Login with two fixed demo accounts, access log                                                       | Added login and access log      |
| Storage         | In-memory only                             | In-memory, plus optional Supabase saving (off unless configured)                                     | Optional extra added            |
| Tests           | T-01 to T-09                               | [N] pytest tests; T-01 uses a simulated AI delay                                                     | Real timing in Section 11       |
| Ordering        | Never                                      | No function for it exists                                                                            | As planned                      |

**Future work:** real accounts with database-enforced roles (for example Supabase Auth), a web interface, supplier lead times per item, and a test with real Store Managers.

## 10. Implementation Summary

The prototype is a command-line Python program. I run `python main.py data\demo_inventory.csv` and log in. It loads the CSV, sets aside rows with missing or invalid required data, and has the Rules Engine calculate daily sales, days of stock, the flag, and the reorder quantity. For flagged items it sends only the calculated facts (never supplier cost) to OpenAI, checks each answer, and falls back to the template when needed. The Store Manager then approves, rejects, or modifies each recommendation, and the review and access logs print at the end. The employee role can upload and view but cannot review or see supplier cost.

**Run it** (full steps in the README): `pip install -r requirements.txt`, copy `.env.example` to `.env` and add the OpenAI key, run `python main.py data\demo_inventory.csv`, and test with `python -m pytest`. Demo accounts (prototype only): `manager` / `manager123` and `employee` / `employee123`. Data: `demo_inventory.csv` (13 rows with bad and zero-sales cases) and `synthetic_inventory_100.csv`.

## 11. Validation Evidence

Run on [date] with `gpt-4.1-mini`. Add a screenshot or text output for each row.

| #   | Run                                       | Result                                                                                      | Tests                        |
| --- | ----------------------------------------- | ------------------------------------------------------------------------------------------- | ---------------------------- |
| 1   | `python -m pytest`                        | [N] passed                                                                                  | T-01 to T-09                 |
| 2   | Manager, `demo_inventory.csv`             | 13 items, 2 invalid, 5 low-stock, 1 manager review, 6 recommendations; AI = 5, TEMPLATE = 0 | T-02, T-03, T-04, T-07, T-08 |
| 3   | Manager review                            | [approve one, reject one, modify one with a reason; paste the review log]                   | T-06                         |
| 4   | Employee login                            | [review denied, supplier cost hidden, access log shows `denied`]                            | T-05                         |
| 5   | No `OPENAI_API_KEY`                       | [message that AI is off; all items use the template]                                        | T-04, T-09                   |
| 6   | `synthetic_inventory_100.csv` with OpenAI | [AI = ? / TEMPLATE = ?; total time in seconds]                                              | T-01                         |
| 7   | Supabase saving (optional)                | [`Saving to Supabase: ON`; screenshots of the three tables; no `supplier_cost` column]      | Section 9                    |

Row 2: Water Filter (negative stock) and Pens (invalid sales) are rejected as insufficient data, five items are low-stock, and Soccer Ball (zero stock, zero sales) goes to the manager with no suggested quantity. For T-01, the pytest test uses a simulated 0.3-second AI delay and finishes a 50-item file in about 0.9 seconds; row 6 is the real OpenAI timing. With one call at a time, only 9 (`gpt-5.5`) and 12 (`gpt-4.1-mini`) of 25 items got AI text. [Confirm from your terminal history.]

## 12. Observed Behavior, Limitations, and Links

**What worked:** The rules gave the expected numbers, including the 7-day edge and zero-sales cases. The AI check and template fallback kept runs from failing. Parallel calls fixed the timeout problem. Employees were blocked from review and supplier cost, and the access log recorded it.

**Limitations:**

- Without Supabase, data is lost when the program closes.
- Demo accounts are fixed in the code. The optional Supabase tables use prototype policies: anyone with the project key can read and write them, and roles are enforced by the program, not the database.
- Only synthetic data was used. I cannot say the explanations help real users.
- The 7-day and 14-day values are fixed, and supplier lead times are not modeled.
- AI text sometimes has small wording problems (for example words stuck together), and the template writes "1 units" for one unit.

**Human authority:** The system cannot place orders. Every recommendation stays pending until the Store Manager decides, and the AI never changes a number.

**Next steps:** real accounts with Supabase Auth and per-role database rules, a simple web page, per-item supplier lead times, and a test with a real store manager.

**Links:** GitHub: [add link] | Demo: [add link] | Run steps: `README.md` and Section 10

## Conclusion

The Low-Stock Detection Pipeline is a working prototype that helps Store Managers find items likely to run out and review reorder recommendations. The rules calculate, the AI writes a checked explanation, and the Store Manager decides. It never places an order. It was tested with synthetic data only, so its value in a real store is unknown. Next steps are testing with a real Store Manager, role-enforced accounts, and keeping data between sessions.

---

## Notes on AI Assistance

**Final Project AI Assistance:** I used Claude (in Claude Code) to help build and test the prototype and update this report. I started from my own design and first version of the code. Claude helped write the Python modules, the pytest tests, the synthetic and demo data, and the updated report sections. I ran the code and tests myself. I decided to use OpenAI, keep the fixed demo accounts, and keep Supabase only as optional storage. I changed or rejected several suggestions: one-at-a-time AI calls were too slow, so I changed them to parallel calls, and I did not use a separate Supabase Auth version Claude built. I listed small output problems (the "1 units" template and AI text with stuck words) as limitations. I never put my API key in the code, the chat, or the repository. Some AI-generated wording remains in places, and I rewrote parts in my own words.

<!-- Add any other AI tools you used (for example ChatGPT) here. -->

**AI Citations** (examples of prompts used):

- Claude (Anthropic). Accessed 2026-09-23. Prompt: "This is my initial draft. Based on the requirements for the deliverable from the previous PDF, is my draft good. Give me suggestions for improvement." https://claude.ai/
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "I have now attached my completed Assignment 1. Use the `cen4010-solution-design` skill and the Assignment 2 materials already in this Project. Treat Assignment 1 as the established baseline..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "The current diagram is too dense when rendered... please redesign Section 6 for visual readability..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-05. Prompt: generate a 2–5 sentence justification for a flagged item using only the supplied calculated facts (AA Batteries 4-pack example in Section 6.5).
- Claude (Anthropic), Claude Code. Accessed [date]. Prompt: "can you make me a few py files to put in my test folder to test my application. You can do one by one if you want." https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed [date]. Prompt: "this is my current assignemnt 2 from weeks ago, what needs updating for my project. Tell em steo by step" https://claude.ai/

## References

Glock, C. H., Syntetos, A. A., & Rekik, Y. (2025). On the measurement of inventory record inaccuracies. _The International Review of Retail, Distribution and Consumer Research_, 1–28. https://doi.org/10.1080/09593969.2025.2608729

Nichols, M. (2024, December 12). _How retailers can master inventory challenges to achieve operational efficiency in 2025_. National Retail Federation. https://nrf.com/blog/how-retailers-can-master-inventory-challenges-to-achieve-operational-efficiency-in-2025

Saha, S., & Sethiya, S. (2024, December 4). _It's a record year for holiday shopping—can your retail fulfillment keep up?_ IBM. https://www.ibm.com/think/insights/holiday-shopping-retail-fulfillment

Blue Link ERP. (n.d.). Disadvantages of low inventory levels. https://www.bluelinkerp.com/blog/disadvantages-low-inventory-levels/
