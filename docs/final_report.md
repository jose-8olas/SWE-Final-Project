# Low-Stock Detection Pipeline

**Date:** 12/1/2026 | **Author:** Jose Olascoaga (jolascoaga2022@fau.edu) | **Course:** CEN 5035-042 Principles of Software Engineering

**Assignment:** Final Project — Updated Solution Design Report (originally Assignment 2)

**GitHub:** [https://github.com/jose-8olas/SWE-Final-Project](https://github.com/jose-8olas/SWE-Final-Project) | **Demo video:** [Watch the demo](PASTE-YOUR-VIDEO-LINK-HERE)

Note: This report updates Assignment 2 to match the prototype I built. I modified sections to make it shorter than my previous version.

---

## 1. Executive Summary

Retail businesses depend on inventory tracking to avoid stockouts and lost sales. Currently, some Authorized Inventory Employees check inventory records manually to decide when items need to be reordered, which is inconsistent. Items that sell quickly can go unnoticed for days, causing stockouts, lost sales, and customers going to competitors. This is why I built the Low-Stock Detection Pipeline, a prototype that analyzes uploaded inventory data, flags items that are running low, and suggests a reorder quantity with a short explanation. A fixed stock threshold is not enough, because two products with the same stock can have very different urgency, so the system flags by days of stock left (stock ÷ average daily sales). I identified the problem by talking with my cousin and uncle, who have retail experience (Section 2.1). The expected improvement is that fast-selling items are caught before they run out, with less manual checking. This report will encompass Inventory analysis and recommendation generation from synthetic CSV data.

**Major constraints:** The system uses synthetic CSV data. A Python file in the GitHub repository generates it, and it can be changed to create larger or smaller files to test the pipeline. All reorder decisions fall under the Store Manager's authority, and regular employees do not have access to decisions.

**Approach:** The pipeline goes beyond a basic low-stock alert by evaluating stock levels and sales velocity rather than relying only on a simple threshold. For example, if an item is considered low-stock at 10 units, items that sell quickly can run out within days, and reorders can take days or weeks. The pipeline also handles incomplete data. When optional data such as profit is missing, it still generates a recommendation. When item name, current stock, or 30-day sales is missing or invalid, it states that a reliable recommendation cannot be calculated. It is a human-reviewed decision-support tool, not an autonomous ordering system. Store Managers can approve, reject, or modify recommendations and keep final authority over purchasing decisions.

**Alternative Approaches:** A basic fixed-threshold alert could flag products below a predetermined stock level, and a fully automated system could place orders without human review. The pipeline takes a middle approach: explainable recommendations based on sales velocity, with the final decision left to the Store Manager.

**Architecture:** The pipeline primarily follows the Decision Intelligence Agentic AI Pipeline architecture from the Guide to Canonical Architectures Document. It also follows some aspects of the Data Intelligence Agentic AI Pipeline architecture, because it analyzes uploaded sales, profit, and stock data. It does not place orders. The Store Manager decides, and outside factors such as holiday weeks or promotions affect the final decision.

---

## 2. Problem Scenario

Retail stores must continuously track inventory to keep products available for customers. Currently, Authorized Inventory Employees check inventory records to see how much stock remains, and must decide which products to flag for reorder, based mainly on current stock and sales velocity.

This manual process is inconsistent. Employees and managers must remember to review the records regularly, so low-stock items can go unnoticed for days or even weeks. When a product becomes unavailable, customers may go to a competitor, resulting in lost sales.

Research on retail inventory practices gives a baseline. The article _On the Measurement of Inventory Record Inaccuracies_ describes audit methods such as gap scans, performed daily or weekly, and cycle counts, performed weekly or monthly for selected products (Glock et al., 2025). These are recurring checks, so they may not continuously evaluate the risk of fast-moving products.

The Low-Stock Detection Pipeline analyzes inventory records uploaded by an Authorized Inventory Employee and identifies items that meet a low-stock condition based on current stock relative to sales velocity, rather than a single fixed threshold. It then generates a reorder recommendation with a justification citing the specific data used.

| Role                              | Relationship to the System                          |
| --------------------------------- | --------------------------------------------------- |
| **Authorized Inventory Employee** | Uploads inventory data                              |
| **Low-Stock Detection Pipeline**  | Flags low-stock items and generates recommendations |
| **Store Manager**                 | Approves, rejects, or modifies recommendations      |
| **Customers**                     | Affected when products run out                      |

### 2.1 Proof of Demand

**Who Cares?** The target users are Store Managers and other Authorized Inventory Employees at small-to-midsize retail stores or warehouses that rely on manual inventory checks. I discussed the problem with my cousin, who has retail experience at a local store, and my uncle, who works at a supermarket. My uncle described inventory tracking as a significant responsibility, since employees must keep track of product count and stock levels. Employees check every week for the amount of product, and items can sell out quickly around holidays or promotions, so some products may be missed. He also said the store's system sometimes shows an item as in stock when there is nothing left. This matters to retail stores because missed reorder windows can translate directly into lost sales and, for a manager, accountability for stock availability on the sales floor. Reducing the amount of manual monitoring required for low-stock items could help Store Managers save time and potentially prevent losses in profit.

**Proof of Demand:** I did not contact a major retailer or organization. The discussions with my cousin and uncle are informal evidence from their retail experience. They pointed to three issues: the need to monitor stock levels, the risk of stockouts when demand is high, and inventory records that may not match actual stock.

I also reviewed public retail articles and websites from online. For example, the National Retail Federation (Nichols, 2024) reports that retailers continue to face significant inventory shortages and stockouts, which lead to lost sales, customer frustration, and lower efficiency. IBM adds that holiday demand makes this worse: inventory information may not reflect actual availability, which can lead to unavailable products, order cancellations, and lost sales (Saha & Sethiya, 2024).

These discussions and sources show that the problem is relevant, but they do not show that the pipeline has been validated by a target retailer. I tested the prototype with synthetic data only. Feedback from real retail users is future work.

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
<div style="max-width: 900px; margin: 0 auto;">

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 14, 'rankSpacing': 22, 'curve': 'basis', 'padding': 8}, 'themeVariables': {'fontSize': '18px'}}}%%
flowchart LR
    A["Employee<br>uploads<br>CSV"] --> B["Pipeline<br>analyzes<br>data"]
    B --> C{"Item<br>result"}
    C -- "Missing<br>data" --> X["Insufficient-<br>data message,<br>AI skipped"]
    C -- "Not low" --> F["No action<br>needed"]
    C -- "Low-stock" --> G["Recommendation<br>generated"]
    C -- "Zero stock,<br>zero sales" --> H
    G --> H["Store<br>Manager<br>approves,<br>rejects, or<br>modifies"]
    H --> J["Store<br>Manager<br>decides<br>whether<br>to order"]

    style A fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style B fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style C fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    style X fill:#FCEBEB,stroke:#A32D2D,color:#501313
    style F fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    style G fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style H fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style J fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
```

</div>
</div>

_Legend: blue/purple = human roles, teal = AI system processing, gray = decision/endpoint, red = insufficient data (AI skipped)._

---

## 4. Functional Requirements and Validation Questions

| ID    | Priority | Functional Requirement                                                                                                                                                                              | Source / Rationale                               | Validation Question                                                | Expected Evidence                                                   |
| ----- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------- |
| FR-01 | High     | An authorized inventory employee or store manager can upload inventory data as CSV (PDF is out of scope).                                                                                           | Staff must provide data to start the analysis.   | Does the system accept and parse a valid CSV?                      | A 50-row file loads with all rows parsed.                           |
| FR-02 | High     | The system analyzes stock, units sold in 30 days, and profit margin when available.                                                                                                                 | Low-stock evaluation needs this data.            | Does the analysis use the available fields?                        | Output values match the uploaded file.                              |
| FR-03 | High     | The Rules Engine flags items with 7 or fewer days of stock left (stock ÷ average daily sales over 30 days). Profit is displayed only.                                                               | The flag must use more than a fixed stock count. | Are items flagged by how fast they sell?                           | A fast and a slow seller with the same stock get different results. |
| FR-04 | High     | Each flagged item gets a reorder recommendation.                                                                                                                                                    | Managers need a proposed action.                 | Does every flagged item get one?                                   | Every flagged item has a recommendation.                            |
| FR-05 | High     | An AI model writes a 2–5 sentence justification citing the calculated data. A predefined template is used if the AI fails validation or times out.                                                  | Managers need to know why an item was flagged.   | Does each recommendation give a reason based on the uploaded data? | Each recommendation has a reason (AI or template).                  |
| FR-06 | High     | The store manager can approve, reject, or modify each recommendation before any action is taken.                                                                                                    | The manager keeps final authority.               | Can the manager decide, and is the decision recorded?              | Statuses are saved correctly after each decision.                   |
| FR-07 | Medium   | Missing fields are noted. Missing optional data (profit) still gives a recommendation. Missing or invalid name, stock, or 30-day sales gives an insufficient-data message and no AI recommendation. | Users need to know what information is missing.  | Does the system tell optional from required missing data?          | Both cases behave as described.                                     |
| FR-08 | High     | Reorder quantity is max(0, average daily sales × 14 − current stock), rounded up. Zero sales and zero stock goes to the store manager with no quantity.                                             | Managers need a proposed quantity.               | Is the reorder quantity correct?                                   | Quantities match the formula (13.33 rounds up to 14).               |

---

## 5. Non-Functional Requirements

| ID     | Priority | Category                | Measurable Requirement                                                                                                                                                          | Source / Rationale                                                |
| ------ | -------- | ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| NFR-01 | Medium   | Response time           | For a CSV of up to 50 items, all recommendations are generated within 20 seconds of upload (timed test).                                                                        | Timely results, though the workflow is file-based, not real time. |
| NFR-02 | High     | Security                | Role-based login; only the store manager and authorized inventory employee roles may upload or view inventory data.                                                             | Inventory, sales, and profit data are business-sensitive.         |
| NFR-03 | High     | Data quality            | Recommendations based on incomplete data are marked, and the missing fields are shown.                                                                                          | Users can judge how much to rely on them.                         |
| NFR-04 | High     | Human authority         | The system never places, transmits, or finalizes an order. store manager approval is required.                                                                                  | Purchasing decisions carry financial risk.                        |
| NFR-05 | Medium   | Readability             | Each recommendation shows item name, current stock, reorder quantity, and a 2–5 sentence justification.                                                                         | Managers must understand it quickly.                              |
| NFR-06 | Medium   | Review status           | Each recommendation has exactly one status: approved, pending review, rejected, or modified.                                                                                    | Supports the review workflow.                                     |
| NFR-07 | High     | Traceability            | Each recommendation references its uploaded file name and row.                                                                                                                  | Managers can verify the source data.                              |
| NFR-08 | Medium   | Privacy                 | Supplier cost and other confidential fields are hidden from users without store manager access.                                                                                 | Confidential data stays with managers.                            |
| NFR-09 | High     | AI operating conditions | AI calls are limited to 5 seconds per item and 15 seconds in total. Only calculated facts are sent (never supplier cost). Failed, slow, or invalid AI answers use the template. | The AI must not delay results or expose data.                     |

## 6. Solution Architecture

### 6.1 Overview

The pipeline uses Decision Intelligence with some Data Intelligence elements (CSV input). It has three parts:

1. **Rules Engine:** calculates daily sales, days of stock, the low-stock flag, and the reorder quantity. Only these rules decide the numbers.
2. **AI explanation:** OpenAI (`gpt-4.1-mini`, set in `.env`) writes a 2–5 sentence explanation for each flagged item from the calculated facts. Calls run in parallel within a 15-second limit and every answer is checked. A template is used if a call fails, is too slow, or fails the check.
3. **Review:** the store manager approves, rejects, or modifies each recommendation, and every decision goes in a review log. The system never places orders.

A login with two roles controls access, and every permission check goes in an access log. Saving results to Supabase is an optional extra, off unless configured.

<img src="figure-6-1-architecture.png" alt="Figure 6.1 Solution Architecture" width="500">

**Figure 6.1:** Solution architecture of the implemented prototype.

### 6.2 How It Works

1. The user logs in
2. The user generates a CSV and it is uploaded.
3. The Rules Engine calculates daily sales, days of stock, and reorder quantity. Items with 7 or fewer days are flagged. Rows with missing required data get an insufficient-data message and skip the AI.
4. Flagged items go to the AI in parallel. Each answer is checked, and failed, slow, or invalid answers use the template. The source (AI or template) is saved.
5. Each recommendation is saved as **Pending review** with its file name, row, and upload ID.
6. The store manager approves, rejects, or modifies it (a modification needs a reason). Every decision is logged and will be reflected in Supabase if connected to Supabase.

### 6.3 Components

| #   | Component                  | Purpose                                               | Inputs → Outputs                                                               | Module                              |
| --- | -------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------ | ----------------------------------- |
| 1   | Upload & Intake            | Read the CSV, record data problems, keep rows         | CSV file → inventory rows + data issues                                        | `csv_handler.py`, `main.py`         |
| 2   | Rules Engine               | Stock days, low-stock flag, reorder quantity          | Valid rows → metrics (daily sales, days left, flag, quantity, missing fields)  | `rules_engine.py`                   |
| 3   | AI Justification and Check | Explanation from facts, validation, template fallback | Calculated facts → checked justification (AI or template)                      | `justification.py`, `llm_client.py` |
| 4   | Recommendations            | Create recommendations and track status               | Metrics + justification → pending recommendation with file, row, and upload ID | `recommendation.py`                 |
| 5   | Review Workbench           | Manager decisions and review log                      | Manager action → new status + review log entry                                 | `review.py`, `review_cli.py`        |
| 6   | Access Control             | Login, roles, permission checks, access log           | Username, password, or action → allow / deny + access log entry                | `access.py`                         |
| 7   | Storage (optional)         | Save to Supabase                                      | Uploads, recommendations, decisions → saved rows (no supplier cost)            | `storage.py`, `schema.sql`          |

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
| Automated ordering                  | Removes the required store manager decision                                                                                                                                  |
| AI decides everything               | Numbers become less predictable and harder to validate                                                                                                                       |
| One AI call at a time               | Tried first; only 9 to 12 of 25 items got AI text within 15 seconds. Parallel calls fixed it.                                                                                |
| Database (SQLite) as the main store | Rejected in Assignment 2 to stay simple. Supabase saving is an optional extra; the program works without it.                                                                 |
| Existing inventory/POS alerts       | May already support reorder levels and sales trends. This prototype combines sales-velocity rules, traceable recommendations, AI explanations, and mandatory manager review. |

**What makes this different:** A fixed alert treats a fast and a slow seller with the same stock alike. This pipeline flags by days of stock left. Existing software can also use sales trends (Blue Link ERP, n.d.), so the difference is the combination: rules calculate, AI only explains, every recommendation traces to a file and row, and the store manager decides.

**Why AI:** The rules do the calculating. The AI only makes each result easier to read. In my demo run, all 5 explanations came from the AI (AI = 5, TEMPLATE = 0). Whether the AI text is clearer than the template for real store managers is untested.

**Example (illustrative item):** AA Batteries 4-pack, stock 10, 90 sold in 30 days, 3.3 days left, reorder 32.

- _Template:_ "AA Batteries 4-pack has 10 units left and sells about 3.0 per day, so about 3.3 days of stock remain. A reorder of 32 units would cover about 14 days."
- _AI:_ "AA Batteries 4-pack is close to running out: only 10 units remain, and it has been selling about 3.0 units per day, which leaves roughly 3.3 days of stock. That is well under the 7-day threshold, so this item was flagged. A reorder of 32 units would bring coverage to about 14 days. Profit margin was not included, so this is based on stock and sales data only."

I generated this AI text with Claude on 2026-10-05, before the prototype existed.

## 7. Solution Design

### 7.1 Interfaces

| ID   | Planned function         | Purpose                                                | Implemented as                                                      |
| ---- | ------------------------ | ------------------------------------------------------ | ------------------------------------------------------------------- |
| I-01 | `upload_inventory_file`  | Upload and begin processing a CSV                      | `load_inventory`, after `require(user, "upload")`                   |
| I-02 | `store_uploaded_rows`    | Store uploaded rows and data issues                    | No separate function; `load_inventory` returns rows kept in memory  |
| I-03 | `get_item_rows`          | Retrieve inventory data                                | `filter_item` (hides supplier cost from employees)                  |
| I-04 | `request_justification`  | Send calculated facts for an AI explanation            | `justify_many`, `build_facts`                                       |
| I-05 | `generate_text`          | Call the external LLM API                              | `make_openai_llm`, `load_llm`                                       |
| I-06 | `check_justification`    | Validate the generated explanation                     | `check_justification`                                               |
| I-07 | `create_recommendation`  | Create a pending recommendation from calculated values | `create_recommendation`                                             |
| I-08 | `list_recommendations`   | Display recommendations for review                     | `run_review_session`, `show_review_summary`                         |
| I-09 | `submit_review_decision` | Record the Store Manager's decision                    | `review_recommendation`                                             |
| I-10 | `authorize`              | Check user permissions                                 | `can`, `require`                                                    |
| I-11 | `send_insufficient_item` | Handle items that lack required data                   | No separate function; `main.py` prints the message and skips the AI |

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

Tests use pytest (`python -m pytest`) and all 130 tests passed. The AI tests use a fake AI function, so they need no API key or internet.

| Test               | Expected Result                                                                     | Test file                                      |
| ------------------ | ----------------------------------------------------------------------------------- | ---------------------------------------------- |
| T-01: 50-item test | All recommendations for a 50-item CSV within 20 seconds                             | `test_performance.py` (simulated AI delay)     |
| T-02: Rules        | Correct stock days, flags, and quantities                                           | `test_rules.py`                                |
| T-03: Data quality | Missing data follows the insufficient-data rules                                    | `test_handler.py`                              |
| T-04: AI           | Invalid or slow AI responses use the template                                       | `test_justification.py`, `test_llm_client.py`  |
| T-05: Roles        | Users do only permitted actions and see permitted data                              | `test_access.py`                               |
| T-06: Review       | Approve, reject, and modify work and are logged                                     | `test_review.py`                               |
| T-07: Zero sales   | Zero sales with stock is not flagged; zero sales and zero stock goes to the manager | `test_rules.py`, `test_recommendation.py`      |
| T-08: Invalid data | Negative or invalid values are marked invalid; no recommendation is made            | `test_handler.py`                              |
| T-09: AI timeout   | When the AI is too slow, the template is used                                       | `test_justification.py`, `test_performance.py` |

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
| NFR-09 | AI Justification and Check                        | I-04, I-05, I-06       | T-04, T-09 |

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

## 10. Implementation Process

The prototype is a command-line Python program. First, I built the initial Python files to generate the CSV and the rules engine. Later, I implemented other Python files, such as the recommendations file, review file, access control file, and other crucial files. I asked Claude to develop test files for me for each file's functionality, and I reviewed them. Some tests did not work as expected, so I had to investigate and communicate with Claude about potential reasons for failure. One problem I encountered is that the AI would generate a recommendation for one item but fail to do so for the rest of the items, so I had to use a different model and configure the LLM API key differently in my code.

**Run it** (full steps in the README): `pip install -r requirements.txt`, copy `.env.example` to `.env` and add the OpenAI key, run `python main.py data\demo_inventory.csv`, and test with `python -m pytest`. Demo accounts (prototype only): `manager` / `manager123` and `employee` / `employee123`. Data: `demo_inventory.csv` (13 rows with bad and zero-sales cases) and `synthetic_inventory_100.csv`.

## 11. Validation Evidence

I ran these checks with `gpt-4.1-mini` (Python 3.13). The table gives the result of each run. The full terminal output is in [https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md](https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md) in the repository.

| #   | Run                                                       | Result                                                                                                                                                                                                       | Tests                        |
| --- | --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------- |
| 1   | `python -m pytest`                                        | 130 passed in 3.50 s                                                                                                                                                                                         | T-01 to T-09                 |
| 2   | `demo_inventory.csv`, AI on                               | 13 items, 2 invalid, 5 low-stock, 1 manager review, 6 recommendations. AI = 5, TEMPLATE = 0.                                                                                                                 | T-02, T-03, T-04, T-07, T-08 |
| 3   | Manager review (AI on, Supabase on)                       | 6 pending → 3 approved, 1 rejected, 2 modified (Desk Lamp 16 → 36; Soccer Ball no quantity → 50). All 6 decisions and reasons appear in the review log.                                                      | T-06                         |
| 4   | Employee login (the run in row 2)                         | Review denied and logged as `denied`. No supplier cost shown.                                                                                                                                                | T-05                         |
| 5   | No `OPENAI_API_KEY`                                       | AI off, AI = 0, TEMPLATE = 5. The run completed normally.                                                                                                                                                    | T-04, T-09                   |
| 6   | `synthetic_inventory_100.csv` with OpenAI (`time_run.py`) | 100 items, 30 flagged (25 with explanations, 5 manager review). AI = 25, TEMPLATE = 0, no fallbacks. Total time 7.0 seconds in one run.                                                                      | T-01                         |
| 7   | Supabase saving (optional)                                | `Saving to Supabase: ON`. After the manager review in row 3, the tables held 1 upload, 6 recommendations, and 6 review log rows. No table has a `supplier_cost` column, since it is treated as confidential. | Section 9                    |

**Employee run (row 4):** `Access denied: the Inventory Employee role cannot review recommendations.` The access log shows `review recommendations | denied`.

**AI explanation vs. template (Dish Soap, same facts):**

- _AI:_ "Dish Soap has approximately 0.76 days of stock left, which is below the low stock threshold of 7 days. The suggested reorder quantity is 70 units to cover the target period of 14 days. This recommendation is based on current stock and average daily sales data."
- _Template:_ "Dish Soap has 4 units left and sells about 5.23 per day, so about 0.76 days of stock remain. A reorder of 70 units would cover about 14 days."

## 12. Observed Behavior, Limitations, and Links

**What worked:** The pipeline gave the expected numbers. The AI check and template fallback kept runs from failing. Employees were blocked from review and making decisions.

**Limitations:**

- Without Supabase, data is lost when the program closes.
- Demo accounts are fixed in the code. The optional Supabase tables use prototype policies: anyone with the project key can read and write them, and roles are enforced by the program, not the database.
- Only synthetic data was used. I cannot say the explanations help real users.
- The 7-day and 14-day values are fixed, and supplier lead times are not modeled.
- AI text sometimes has small wording problems (for example words stuck together), and the template writes "1 units" for one unit.

**Human authority:** The system cannot place orders. Every recommendation stays pending until the store manager decides, and the AI never changes a number.

**Next steps:** real accounts with Supabase Auth and per-role database rules, a simple web page, and a test with a real store manager.

## Conclusion

The Low-Stock Detection Pipeline is a working prototype that helps store managers find items likely to run out and review reorder recommendations. The rules calculate, the AI writes a checked explanation, and the store manager decides. It never places an order. It was tested with synthetic data only, so its value in a real store is unknown. Next steps are testing with a real store manager, role-enforced accounts, and keeping data between sessions.

---

## Notes on AI Assistance

**Final Project AI Assistance:** I used Claude (in Claude Code) to help build and test the prototype and update this report. I started from my own design and first version of my report. I gradually implemented generated text from Claude. I would look over and analyze the text from Claude and modify any part of the generated text that did not follow the requirements of my pipeline. Additionally, for the code section, I started off by creating the code myself and using Claude as a coding assistant. I would prompt Claude to suggest optimal and improved code. I tested the generated code and implemented it in my code files.

**AI Citations** (examples of prompts used):

- Claude (Anthropic). Accessed 2026-09-23. Prompt: "This is my initial draft. Based on the requirements for the deliverable from the previous PDF, is my draft good. Give me suggestions for improvement." https://claude.ai/
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "I have now attached my completed Assignment 1. Use the `cen4010-solution-design` skill and the Assignment 2 materials already in this Project. Treat Assignment 1 as the established baseline..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "The current diagram is too dense when rendered... please redesign Section 6 for visual readability..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-05. Prompt: generate a 2–5 sentence justification for a flagged item using only the supplied calculated facts (AA Batteries 4-pack example in Section 6.5).
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "update my rules_engine.py so that it reflects my actual rules for my pipeline" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "update my project so that it can incorporate supabase. Give me the skeleton code first" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "can you make me a few py files to put in my test folder to test my application. You can do one by one if you want." https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-29. Prompt: "this is my current assignemnt 2 from weeks ago, what needs updating for my project. Tell em step by step" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-29. Prompt: "condense my functional and nonfunctional requirements. it must match my current pipeline I have built earlier." https://claude.ai/

## References

Glock, C. H., Syntetos, A. A., & Rekik, Y. (2025). On the measurement of inventory record inaccuracies. _The International Review of Retail, Distribution and Consumer Research_, 1–28. https://doi.org/10.1080/09593969.2025.2608729

Nichols, M. (2024, December 12). _How retailers can master inventory challenges to achieve operational efficiency in 2025_. National Retail Federation. https://nrf.com/blog/how-retailers-can-master-inventory-challenges-to-achieve-operational-efficiency-in-2025

Saha, S., & Sethiya, S. (2024, December 4). _It's a record year for holiday shopping—can your retail fulfillment keep up?_ IBM. https://www.ibm.com/think/insights/holiday-shopping-retail-fulfillment

Blue Link ERP. (n.d.). Disadvantages of low inventory levels. https://www.bluelinkerp.com/blog/disadvantages-low-inventory-levels/
