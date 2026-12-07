# Low-Stock Detection Pipeline Final Report

**Date:** 12/6/2026 | **Author:** Jose Olascoaga (jolascoaga2022@fau.edu) | **Course:** CEN 5035-042 Principles of Software Engineering

**GitHub:** [https://github.com/jose-8olas/SWE-Final-Project](https://github.com/jose-8olas/SWE-Final-Project)| **Demo video:** [https://youtu.be/oVgbgXcNKC0](https://youtu.be/oVgbgXcNKC0)

**Validation Evidence:** [https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md](https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md) |

Note: This report updates Assignment 2 to match the prototype I built. I modified sections to make it shorter than my previous version.

---

## 1. Executive Summary

Retail businesses depend on accurate, timely inventory tracking to avoid unavailability of products and loss in sales. Currently, authorized inventory employees check inventory records manually to determine when items need to be reordered. This manual review can be very inconsistent, as employees and managers may miss items that decrease in stock quickly, resulting in delayed deliveries or loss in sales. I identified this problem through observation of common retail inventory workflows, where inventory decisions rely on manual spreadsheet or system checks rather than proactive monitoring. Store managers need a reliable way to know which items to reorder, and when, before products run out.

I propose the Low-Stock Detection Pipeline, an AI system that analyzes uploaded inventory data such as stock levels, sales, and profit, flags items that meet a low-stock condition, and generates reorder recommendations with an explanation. The system will evaluate stock and daily sales rather than relying solely on a threshold number. For example, two products with identical stock levels can have very different urgency depending on how quickly they sell. It is the store manager's responsibility to approve, reject, or modify every recommendation before ordering more products. The expected improvement is that fast-selling items are flagged earlier, store managers spend less time checking, and recommendations make it easier for managers to finalize their decisions.

**Scope and Constraints:** The system relies on data manually uploaded by the user (CSV) rather than a live inventory. It will only generate recommendations from synthetic data and will not deal with automatic reordering or real-time data. Also, all reorder decisions fall under the store manager's authority. Additionally, the Low-Stock Detection Pipeline goes beyond a basic low-stock alert by evaluating stock and daily sales rather than relying only on a simple threshold. The requirements in Section 4 support the decision to build and validate this prototype.

**Proposed Approach and Architecture:** In my approach to this pipeline, when optional data such as profit is unavailable, the system can still generate a recommendation using the required inventory data. However, when required data is missing or invalid, the system cannot form a reliable recommendation. Other approaches rely on basic thresholds, while other systems are fully automated. My approach is different because it takes into account factors like daily sales to generate recommendations, and AI helps with creating these explanations. However, the final decision falls under the store manager. Now, the Low-Stock Detection Pipeline primarily follows the Decision Intelligence Agentic AI Pipeline architecture. Also, the pipeline analyzes uploaded data, such as sales, profit, and stock quantity (following some aspects of the Data Intelligence Agentic AI Pipeline architecture). Outside factors, such as holiday weeks or promotions, affect the store manager's final decision.

---

## 2. Problem Scenario

Retail stores must continuously track inventory to ensure products remain available for customers. Currently, Authorized Inventory Employees check inventory records to determine how much stock remains for each product. This manual review process is inconsistent. Because checks depend on staff remembering to review records regularly, items meeting a low-stock condition can go unnoticed for days. When a product becomes unavailable, customers who want it cannot purchase it and are likely to buy from a competitor instead. This results in lost sales and can also affect customer loyalty.

A simple fixed stock-count threshold is not, by itself, a signal of urgency. Two products with the same remaining stock can represent very different levels of risk depending on how frequently each one is purchased. For example, an item that does not sell quickly, with 10 units left may not need attention for weeks, while an item that sells out quickly within days, with the same number of units remaining may sell out within a day. A meaningful low-stock condition therefore needs to account for stock level relative to daily sales. Profit is recorded when available but does not affect the condition.

Additionally, research on retail inventory practices provides a baseline for how inventory is monitored in retail environments. The research article _On the Measurement of Inventory Record Inaccuracies_ describes several inventory-audit methods reported by retailers, including gap scans that may be performed daily or weekly to identify and investigate shelf stockouts and cycle counts that may be performed weekly or monthly for selected products (Glock et al., 2025). These practices demonstrate that inventory monitoring can involve recurring checks of inventory records and physical stock. However, recurring checks may not continuously evaluate the risk associated with fast-moving products. The store manager reviews every recommendation the pipeline produces. The store manager may approve, reject, or modify each recommendation, and is the only stakeholder authorized to act on it. The pipeline does not place orders on its own. This retained human authority ensures that final purchasing decisions, which carry financial risk, remain with a human who can weigh factors the system may not capture, such as an upcoming promotion, product delivery delays, or a seasonal demand shift.

| Role                              | Relationship to the System                                                                                              |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| **Authorized Inventory Employee** | Uploads inventory data.                                                                                                 |
| **Low-Stock Detection Pipeline**  | Analyzes uploaded data and identifies potential low-stock items. It also generates recommendations with justifications. |
| **Store Manager**                 | Approves, rejects, or modifies recommendations.                                                                         |
| **Customers**                     | Affected stakeholder when products run out                                                                              |

### 2.1 Proof of Demand

**Who Cares?** The target-user group for this system are specifically store managers and other authorized inventory employees at small-to-midsize retail stores or warehouse locations who currently rely on manual inventory checks. I discussed the inventory problem with my cousin, who has previous retail experience at a local store. My uncle has more experience in this area as he currently works at a supermarket. He described inventory tracking as a significant responsibility because employees must continually monitor product availability and stock levels. It was mentioned that stock checks are held every week by employees in charge for looking over inventory. Also, his store managers mentioned having a hard time keeping track of items, and a system that facilitates the job would be extremely helpful. We talked about holiday times and how items can go out of stock quickly during holidays or promotions. Sometimes, the current store's system may reflect that there are items in-stock, but in reality there are no products left. This problem matters to retail stores because employees may not reorder more product. This will result in lost sales and, for a manager, accountability for stock availability on the sales floor. Reducing the amount of manual monitoring required for low-stock items could help store managers save time and potentially prevent losses in profit.

**Proof of Demand:** For this section, there were only informal conversations and no contact with actual large businesses. Instead, the discussions with my cousin and uncle provided informal supporting evidence based on their retail experience. After those discussions, I identified certain issues with existing workflows. These issues include the need to monitor stock levels, the risk of stockouts due to high product demand, and the possibility that inventory records do not reflect actual stock levels.

Additionally, I reviewed publicly available retail operations guidance and industry reports. For example, the National Retail Federation (Nichols, 2024) reports that retailers continue to face significant challenges from inventory shortages and stockouts. These shortages can lead to lost sales, customer frustration, and reduced operational efficiency. IBM also explains why retailers must prepare for holiday shopping. Inventory information may not accurately reflect the actual availability of products. This would lead to unavailability for customers, order cancellations, and potential lost sales, especially during the holiday season (Saha & Sethiya, 2024). These discussions and industry sources support the relevance of the inventory-monitoring problem, but they do not establish that the proposed pipeline has been validated by a target retailer. The Final Project will use synthetic inventory scenarios to validate the calculations and workflow, while evaluation with intended users remains future work.

## 3. Scenario Reference Diagram

### 3.1 Current Workflow

<div align="center">
<div style="max-width: 700px; margin: 0 auto;">

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 14, 'rankSpacing': 22, 'curve': 'basis', 'padding': 8}, 'themeVariables': {'fontSize': '22px'}}}%%
flowchart LR
    A["Authorized<br>Inventory<br>Employee"] --> B["Periodically<br>checks<br>inventory<br>records"]
    B --> C{"Item<br>looks<br>low?"}
    C -- Yes --> D["Flags item<br>for reorder"]
    C -- "No / missed" --> E["Fast-selling<br>item goes<br>unnoticed"]
    E --> F["Stockout:<br>lost sales"]
    D --> G["Store<br>Manager<br>decides<br>whether<br>to order"]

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
<div style="max-width: 700px; margin: 0 auto;">

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 14, 'rankSpacing': 22, 'curve': 'basis', 'padding': 8}, 'themeVariables': {'fontSize': '22px'}}}%%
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

### 3.3 Solution Architecture (Implemented Prototype)

<img src="figure-5-1-architecture.png" alt="Figure 3.3 Solution Architecture" width="600">

**Figure 3.3:** Solution architecture of the implemented prototype. Section 5 explains each part.

## 4. Requirement Analysis

### 4.1 Functional Requirements and Validation Questions

| ID    | Priority | Functional Requirement                                                                                                                                                                              | Source / Rationale                               | Validation Question                                                                        | Expected Evidence                                                                                                                 |
| ----- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| FR-01 | High     | An authorized inventory employee or store manager can upload inventory data as CSV (PDF is out of scope).                                                                                           | Staff must provide data to start the analysis.   | Does the system accept and parse a valid CSV?                                              | For CSV files like **demo_inventory.csv** and **synthetic_inventory_100.csv**, every row is either parsed or reported as invalid. |
| FR-02 | High     | The system reads stock, units sold in 30 days, and profit margin when available.                                                                                                                    | Low-stock evaluation needs this data.            | Does the analysis use the available fields?                                                | Output values match the uploaded file.                                                                                            |
| FR-03 | High     | The Rules Engine flags items with 7 or fewer days of stock left (stock ÷ average daily sales over 30 days). Profit is recorded only.                                                                | The flag must use more than a fixed stock count. | Are items flagged by how fast they sell?                                                   | A fast and a slow seller with the same stock get different results.                                                               |
| FR-04 | High     | Each flagged item gets a recommendation with a reorder quantity. An item with zero stock and zero sales goes to the store manager for review with no quantity.                                      | Managers need a proposed action.                 | Does every flagged item get one?                                                           | Every flagged item has a recommendation; the zero-stock, zero-sales item has no quantity.                                         |
| FR-05 | High     | An AI model writes a 2–5 sentence justification citing the calculated data. A predefined template is used if the AI fails validation or times out.                                                  | Managers need to know why an item was flagged.   | Does each recommendation with a reorder quantity give a reason based on the uploaded data? | Each recommendation with a reorder quantity has a reason (AI or template).                                                        |
| FR-06 | High     | The store manager can approve, reject, or modify each recommendation before any action is taken.                                                                                                    | The manager keeps final authority.               | Can the manager decide, and is the decision recorded?                                      | Statuses are saved correctly after each decision.                                                                                 |
| FR-07 | Medium   | Missing fields are noted. Missing optional data (profit) still gives a recommendation. Missing or invalid name, stock, or 30-day sales gives an insufficient-data message and no AI recommendation. | Users need to know what information is missing.  | Does the system tell optional from required missing data?                                  | Both cases behave as described.                                                                                                   |
| FR-08 | High     | Reorder quantity is max(0, average daily sales × 14 − current stock), rounded up. Zero sales and zero stock goes to the store manager with no quantity.                                             | Managers need a proposed quantity.               | Is the reorder quantity correct?                                                           | Quantities match the formula (13.33 rounds up to 14).                                                                             |

### 4.2 Non-Functional Requirements

| ID     | Priority | Category                | Measurable Requirement                                                                                                                                                              | Source / Rationale                                                |
| ------ | -------- | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| NFR-01 | Medium   | Response time           | For a CSV of up to 50 items, all recommendations are generated within 20 seconds of upload (timed test).                                                                            | Timely results, though the workflow is file-based, not real time. |
| NFR-02 | High     | Security                | Role-based login; only the store manager and authorized inventory employee roles may upload or view inventory data.                                                                 | Inventory, sales, and profit data are business-sensitive.         |
| NFR-03 | High     | Data quality            | Recommendations based on incomplete data are marked, and the missing fields are shown.                                                                                              | Users can judge how much to rely on them.                         |
| NFR-04 | High     | Human authority         | The system never places, transmits, or finalizes an order. store manager approval is required.                                                                                      | Purchasing decisions carry financial risk.                        |
| NFR-05 | Medium   | Readability             | Each recommendation shows item name and current stock. Items with sales also show a reorder quantity and a 2–5 sentence justification. A zero-stock, zero-sales item shows neither. | Managers must understand it quickly.                              |
| NFR-06 | Medium   | Review status           | Each recommendation has exactly one status: approved, pending review, rejected, or modified.                                                                                        | Supports the review workflow.                                     |
| NFR-07 | High     | Traceability            | Each recommendation references its uploaded file name and row.                                                                                                                      | Managers can verify the source data.                              |
| NFR-08 | Medium   | Privacy                 | Supplier cost and other confidential fields are hidden from users without store manager access.                                                                                     | Confidential data stays with managers.                            |
| NFR-09 | High     | AI operating conditions | AI calls are limited to 5 seconds per item and 15 seconds in total. Only calculated facts are sent (never supplier cost). Failed, slow, or invalid AI answers use the template.     | The AI must not delay results or expose data.                     |

## 5. Solution Architecture

### 5.1 Overview

The pipeline uses Decision Intelligence with some Data Intelligence elements (CSV input). It has three parts:

1. **Rules Engine:** This component is in charge of calculating daily sales, days of stock, reorder amount, as well as other important calculations.
2. **AI explanation:** AI will be used to write the explanation based on the provided data and calculations. The recommendation will be around 2-5 sentences for each item that is flagged. If a call is to fail for some reason, there is a fallback template that is provided.
3. **Review:** The final decision falls under the store manager. He or she can approve, reject, and modify the recommendations. All decisions are logged and saved into Supabase (if configured). However, it is important to consider that the system will never place orders.

Note: The project provides a login with two roles that control access, and every permission check goes in an access log.

### 5.2 How Does the System Work?

1. The user logs in.
2. The user uploads a CSV file (they can generate their own).
3. The Rules Engine calculates daily sales, days of stock, and reorder quantity. Items with 7 or fewer days are flagged.
4. Flagged items go to the AI in parallel. Each answer is checked, and failed, slow, or invalid answers use the template. The source (AI or template) is saved.
5. Each recommendation is saved as **Pending review** with its file name, row, and upload ID.
6. The store manager approves, rejects, or modifies it (a modification needs a reason). Every decision is logged and will be reflected in Supabase if configured.

**Exception Paths**

- If a required value is missing or negative, the system will return a message clarifying that it has insufficient data and will skip the AI section.
- If the AI fails or is too slow, it will default to the template.
- If an item has zero stock and zero sales, it is sent to the store manager for review with no reorder quantity and no days left, because neither can be calculated.
- If the user has no OpenAI key, then the system will run without AI and use the built-in template.
- If an employee logs in, they will not be able to approve, modify, or reject recommendations and they are denied access to these actions.
- If Supabase is not set up, the results will stay local. When the program ends they will not be saved.

### 5.3 Components

| #   | Component                  | Purpose                                               | Inputs → Outputs                                                               | Module                                  |
| --- | -------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------- |
| 1   | Upload & Intake            | Read the CSV, record data problems, keep rows         | CSV file → inventory rows + data issues                                        | **csv_handler.py**, **main.py**         |
| 2   | Rules Engine               | Stock days, low-stock flag, reorder quantity          | Valid rows → metrics (daily sales, days left, flag, quantity, missing fields)  | **rules_engine.py**                     |
| 3   | AI Justification and Check | Explanation from facts, validation, template fallback | Calculated facts → checked justification (AI or template)                      | **justification.py**, **llm_client.py** |
| 4   | Recommendations            | Create recommendations and track status               | Metrics + justification → pending recommendation with file, row, and upload ID | **recommendation.py**                   |
| 5   | Review Workbench           | Manager decisions and review log                      | Manager action → new status + review log entry                                 | **review.py**, **review_cli.py**        |
| 6   | Access Control             | Login, roles, permission checks, access log           | Username, password, or action → allow / deny + access log entry                | **access.py**                           |
| 7   | Storage (optional)         | Save to Supabase                                      | Uploads, recommendations, decisions → saved rows (no supplier cost)            | **storage.py**, **schema.sql**          |

### 5.4 Controls

| Control                  | Purpose                                                                                                                                   |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Roles and access log     | Restrict actions by role; log every check. Supplier cost is hidden from employees and never sent to the AI or saved                       |
| Data validation          | Report missing or invalid data; never guess values                                                                                        |
| Rules control numbers    | Only the rules flag items or set quantities                                                                                               |
| AI limits and validation | Fixed instructions kept separate from item data; 5 s per call, 15 s total; 2–5 sentences, only supplied numbers, no ordering instructions |
| Human decision           | Manager review required; decided items locked; no function for placing orders                                                             |
| Secrets                  | API key stays in **.env**; errors show only the error type                                                                                |

### 5.5 Alternatives Considered

| Alternative                         | Reason Not Chosen                                                                                                                                                                                                         |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fixed stock-count alert             | Ignores how quickly an item sells                                                                                                                                                                                         |
| Automated ordering                  | Removes the required store manager decision                                                                                                                                                                               |
| AI decides everything               | Numbers become less predictable and harder to validate                                                                                                                                                                    |
| Chatbot for inventory questions     | A manager would have to ask each time, and there would be no stored recommendation, status, or review log                                                                                                                 |
| One AI call at a time               | Tried first with the default model (gpt-5.5), but only a few items got AI text within 15 seconds and then did not generate for the rest. I switched to gpt-4.1-mini and then all flagged items got the generated AI text. |
| Database (SQLite) as the main store | Rejected it in Assignment 2 to stay simple. Supabase saving is an optional extra; the program works without it.                                                                                                           |
| Existing inventory/POS alerts       | May already support reorder levels and sales trends. This prototype combines daily-sales rules, traceable recommendations, AI explanations, and mandatory manager review.                                                 |

**What makes this different:** Existing software can also use sales trends (Blue Link ERP, n.d.), so the pipeline does not use a new component. What makes it different is the combination. The pipeline developed in this project combines a Rules Engine and an AI component. The Rules Engine calculates days of stock and reorder quantity, and the AI only writes the explanation. The store manager makes the final decision. The pipeline also produces the recommendation and its explanation automatically for each flagged item, so the manager reviews results instead of analyzing each product.

**Why AI:** The pipeline creates a recommendation with an explanation automatically for each low-stock item, so the user does not need to analyze and go through each product one by one. AI makes it easier to understand the results from the Rules Engine's calculations by writing the explanation in plain language. When I tested my pipeline on a small dataset, all 5 explanations came from the AI (AI = 5, TEMPLATE = 0). I did not compare the AI explanations with the template on real users, so the added value of the AI over the template remains to be tested.

**Example (illustrative item):** AA Batteries 4-pack, stock 10, 90 sold in 30 days, 3.3 days left, reorder 32.

- _Template:_ "AA Batteries 4-pack has 10 units left and sells about 3.0 per day, so about 3.3 days of stock remain. A reorder of 32 units would cover about 14 days."
- _AI:_ "AA Batteries 4-pack is close to running out: only 10 units remain, and it has been selling about 3.0 units per day, which leaves roughly 3.3 days of stock. That is well under the 7-day threshold, so this item was flagged. A reorder of 32 units would bring coverage to about 14 days. Profit margin was not included, so this is based on stock and sales data only."

I generated this AI text with Claude on 2026-10-05, before the prototype existed.

## 6. Solution Design

### 6.1 Interfaces

| ID   | Planned function           | Purpose                                                | Implemented as                                                        |
| ---- | -------------------------- | ------------------------------------------------------ | --------------------------------------------------------------------- |
| I-01 | **upload_inventory_file**  | Upload and begin processing a CSV                      | **load_inventory**, after **require(user, "upload")**                 |
| I-02 | **store_uploaded_rows**    | Store uploaded rows and data issues                    | No separate function; **load_inventory** returns rows kept in memory  |
| I-03 | **get_item_rows**          | Retrieve inventory data                                | **filter_item** (hides supplier cost from employees)                  |
| I-04 | **request_justification**  | Send calculated facts for an AI explanation            | **justify_many**, **build_facts**                                     |
| I-05 | **generate_text**          | Call the external LLM API                              | **make_openai_llm**, **load_llm**                                     |
| I-06 | **check_justification**    | Validate the generated explanation                     | **check_justification**                                               |
| I-07 | **create_recommendation**  | Create a pending recommendation from calculated values | **create_recommendation**                                             |
| I-08 | **list_recommendations**   | Display recommendations for review                     | **run_review_session**, **show_review_summary**                       |
| I-09 | **submit_review_decision** | Record the Store Manager's decision                    | **review_recommendation**                                             |
| I-10 | **authorize**              | Check user permissions                                 | **can**, **require**                                                  |
| I-11 | **send_insufficient_item** | Handle items that lack required data                   | No separate function; **main.py** prints the message and skips the AI |

The Rules Engine is **calculate_inventory_metrics**. Optional saving uses **save_upload**, **save_recommendations**, and **save_review**.

### 6.2 Processing Rules

| Rule              | Definition                                                                                            |
| ----------------- | ----------------------------------------------------------------------------------------------------- |
| Daily sales       | **units_sold_30d / 30**                                                                               |
| Days of stock     | **current_stock / average_daily_sales**                                                               |
| Low-stock         | Flag when **days_left <= 7**                                                                          |
| Reorder quantity  | **ceil(max(0, average_daily_sales \* 14 - current_stock))**                                           |
| Zero sales        | With stock: not flagged. With zero stock: flagged for manager review, no quantity, no AI or template. |
| Insufficient data | Missing or invalid name, stock, or sales: reported and skipped                                        |
| Profit            | Recorded only                                                                                         |

Required CSV fields: **item_name**, **current_stock**, **units_sold_30d**. Optional: profit and supplier cost. Example: 10 units with 90 sold gives 3.3 days left, flagged, reorder 32; 10 units with 6 sold gives 50 days, not flagged. The pipeline assumes delivery in 7 days or less and does not track supplier lead times, so the manager adjusts quantities. The 7-day and 14-day values are prototype parameters tested only on synthetic data.

### 6.3 Data and Review Rules

- Only calculated facts for flagged items go to the AI. Raw rows and supplier cost are never sent.
- AI text must be 2–5 sentences, use only supplied numbers, state the days left and reorder quantity, and not tell the reader to order. Otherwise the template is used. Each recommendation records AI or TEMPLATE.
- A modification needs a reason and a whole-number quantity of at least 1. The original quantity and justification are kept. Decided recommendations are locked.
- Roles: employees can upload and view; managers can also review and see supplier cost. Permissions are checked before protected actions and logged.

**Fallback template:** "{item} has {stock} units left and sells about {avg} per day, so about {days} days of stock remain. A reorder of {qty} units would cover about 14 days." **Insufficient data:** "A reliable recommendation cannot be calculated for {item}." plus the problems found.

### 6.4 Error Handling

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

### 6.5 Information Flow

CSV → inventory row → Rules Engine → flag + quantity → AI explanation or template → recommendation → Store Manager decision → review log. In the code these are plain Python dictionaries. Statuses are Pending Review, Approved, Rejected, and Modified.

## 7. Implementation Guidelines

**Scope:** Python + CSV, OpenAI, a login with two fixed demo accounts, and optional Supabase saving. **Out of scope:** PDF upload, outside integrations, automated ordering, export, real account management.

**Order:** The non-AI part was built and tested first: CSV intake, Rules Engine, recommendations, access control, manager review, then AI integration, then full timing and validation tests.

**AI-assisted development boundaries:** Claude proposed code, tests, and report text. I reviewed each, ran the tests, and made the final decisions on the thresholds, the roles, and what the AI is allowed to do. The AI only writes explanations and it never calculates numbers, flags items, or places orders for the store managers.

### 7.1 Tests

Tests use pytest (**python -m pytest**) and all 117 tests passed. The AI tests use a fake AI function, so they need no API key or internet.

| Test               | Expected Result                                                                     | Test file                                          |
| ------------------ | ----------------------------------------------------------------------------------- | -------------------------------------------------- |
| T-01: 50-item test | All recommendations for a 50-item CSV within 20 seconds                             | **test_performance.py** (simulated AI delay)       |
| T-02: Rules        | Correct stock days, flags, and quantities                                           | **test_rules.py**                                  |
| T-03: Data quality | Missing data follows the insufficient-data rules                                    | **test_handler.py**                                |
| T-04: AI           | Invalid or slow AI responses use the template                                       | **test_justification.py**, **test_llm_client.py**  |
| T-05: Roles        | Users do only permitted actions and see permitted data                              | **test_access.py**                                 |
| T-06: Review       | Approve, reject, and modify work and are logged                                     | **test_review.py**                                 |
| T-07: Zero sales   | Zero sales with stock is not flagged; zero sales and zero stock goes to the manager | **test_rules.py**, **test_recommendation.py**      |
| T-08: Invalid data | Negative or invalid values are marked invalid; no recommendation is made            | **test_handler.py**                                |
| T-09: AI timeout   | When the AI is too slow, the template is used                                       | **test_justification.py**, **test_performance.py** |

**test_storage.py** covers the optional Supabase saving with a fake client.

### 7.2 Requirement Traceability

| Req    | Components                                        | Interfaces             | Tests      |
| ------ | ------------------------------------------------- | ---------------------- | ---------- |
| FR-01  | Upload & Intake, Access Control                   | I-01, I-02, I-10       | T-01, T-03 |
| FR-02  | Upload & Intake, Rules Engine                     | I-03                   | T-01, T-02 |
| FR-03  | Rules Engine                                      | I-03                   | T-02       |
| FR-04  | Rules Engine, Recommendations                     | I-03, I-07             | T-02, T-07 |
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

## 8. Planned vs. Implemented

| Area            | Planned in Assignment 2                    | Implemented                                                                                          | Difference                      |
| --------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------- | ------------------------------- |
| Input and rules | CSV validation, 7-day flag, 14-day reorder | **load_inventory**, **calculate_inventory_metrics**                                                  | As planned                      |
| AI              | LLM to be chosen; one call per item        | OpenAI; parallel calls (8 at a time) within the same limits; stricter check; AI or TEMPLATE recorded | Provider chosen; parallel calls |
| Manager review  | Approve, reject, modify with a reason      | Same; decided items locked; quantity validated                                                       | Added lock and quantity check   |
| Access control  | Two roles, supplier cost hidden            | Login with two fixed demo accounts, access log                                                       | Added login and access log      |
| Storage         | In-memory only                             | In-memory, plus optional Supabase saving (off unless configured)                                     | Optional extra added            |
| Tests           | T-01 to T-09                               | 117 pytest tests; T-01 uses a simulated AI delay                                                     | Real timing in Section 10       |
| Ordering        | Never                                      | No function for it exists                                                                            | As planned                      |

**Changes made after implementation evidence**

1. I switched the AI model to gpt-4.1-mini and made the calls parallel because the default model recommended by Claude did not generate explanations for all flagged items. After the change, all flagged items got AI text.
2. I added a login and an access log to enforce roles. There is a manager account and an employee account. Employees can upload and view data, but they cannot approve, reject, or modify recommendations. When an employee tried to review, it was denied and logged.
3. I added Supabase as an extra feature. Without it, the program runs locally, and when it ends all data is lost. With it, the results are saved.

## 9. Implementation Process

The prototype is a command-line Python program. First, I built the initial Python files to generate the CSV and the rules engine. Additionally, I built the non-AI parts and tested them before setting up the AI. I implemented the recommendations file, review file, access control file, and other crucial files. I asked Claude to develop test files for me for each file's functionality, and I reviewed them. Some tests did not work as expected, so I had to investigate and communicate with Claude about potential reasons for failure.

After that, I worked on the AI step and added Supabase saving as an extra feature, and I ran tests on it as well. I made the final decisions on the thresholds, the roles of managers and employees, and what the AI is allowed to do. One problem I encountered is that the AI would generate a recommendation for only a few items but fail to do so for the rest of the items, so I had to use a different model in my code.

Setup, run, and test steps are in the README of the repository (link at the top of this report).

## 10. Validation Evidence

I ran these checks with gpt-4.1-mini (Python 3.13). The table gives the result of each run. The full terminal output is in [https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md](https://github.com/jose-8olas/SWE-Final-Project/blob/main/docs/validation-evidence.md) in the repository.

| #   | Run                                                           | Result                                                                                                                                                                                                           | Tests                        |
| --- | ------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| 1   | **python -m pytest**                                          | 117 passed in 3.43 seconds                                                                                                                                                                                       | T-01 to T-09                 |
| 2   | **demo_inventory.csv**, AI on                                 | 13 items, 2 invalid, 5 low-stock, 1 manager review, 6 recommendations. AI = 5, TEMPLATE = 0.                                                                                                                     | T-02, T-03, T-04, T-07, T-08 |
| 3   | Employee login (the run in row 2)                             | Review denied and logged as **denied**. No supplier cost shown.                                                                                                                                                  | T-05                         |
| 4   | Manager review (AI on, Supabase on)                           | 6 pending → 3 approved, 1 rejected, 2 modified (Desk Lamp 16 → 36; Soccer Ball no quantity → 30). All 6 decisions and reasons appear in the review log.                                                          | T-06                         |
| 5   | No **OPENAI_API_KEY**                                         | AI off, AI = 0, TEMPLATE = 5. The run completed normally.                                                                                                                                                        | T-04, T-09                   |
| 6   | **synthetic_inventory_100.csv** with OpenAI (**time_run.py**) | 100 items, 30 flagged (25 with explanations, 5 manager review). AI = 25, TEMPLATE = 0, no fallbacks. Total time 7.0 seconds in one run.                                                                          | T-01                         |
| 7   | Supabase saving (optional)                                    | **Saving to Supabase: ON**. After the manager review in row 4, the tables held 1 upload, 6 recommendations, and 6 review log rows. No table has a **supplier_cost** column, since it is treated as confidential. | -                            |

**Sample run (manager, Run 4, condensed).** The full output is in **docs/validation-evidence.md**.

```
> python main.py data\demo_inventory.csv
Logged in as manager (Store Manager)
AI justifications: ON (model gpt-4.1-mini)
Saving to Supabase: ON

--- INSUFFICIENT DATA ---
Row 14 (demo_inventory.csv): A reliable recommendation cannot be calculated for Pens. Invalid units sold.
[...]
Dish Soap - LOW STOCK
Days remaining: 0.76
Recommended reorder: 70
Supplier cost (confidential): 108.11
[...]
Soccer Ball - MANAGER REVIEW REQUIRED

Justification sources: AI = 5 | TEMPLATE = 0
[...]
--- REVIEW LOG ---
2026-12-04T21:41:17 | manager | Desk Lamp | modify -> 36 | pending review -> modified | reason: need more lamps to sell
2026-12-04T21:42:09 | manager | Soccer Ball | modify -> 30 | pending review -> modified | reason: there are no products left so we need more as soon as possible
[...]
```

## 11. Observed Behavior, Limitations, and Next Steps

**What worked:** The pipeline gave the expected numbers. The AI check and template fallback kept runs from failing. Employees were blocked from review and making decisions.

**Limitations:**

- Without Supabase, data is lost when the program ends.
- Demo accounts are fixed in the code. The optional Supabase tables use prototype policies: anyone with the project key can read and write them, and roles are enforced by the program, not the database.
- Only synthetic data was used. I cannot say the explanations help real users.
- The 7-day and 14-day values are fixed, and supplier lead times are not modeled.
- AI text sometimes has small wording problems (for example words stuck together), and the template writes "1 units" for one unit.

**What's next:** Test this prototype with real scenarios and real data as well. Also, an interactive web application would be very useful for the users. Additionally, add real accounts that handle proper access control and take seasonal trends into account.

## Conclusion

The Low-Stock Detection Pipeline is a working prototype that helps small retail stores detect items that are low-stock and help decide for future product reorder. The pipeline incorporates a Rules Engine that helps with calculations, such as days of stock left and daily sales. The AI component helps write the explanation for each item. Finally, the store manager will be responsible for the final decision to modify, approve, or reject the recommendation.

## Notes on AI Assistance

**Final Project AI Assistance:** I used Claude (in Claude Code) to help build and test the prototype and update this report. I started from my own design and first version of my report. I gradually implemented generated text from Claude. I would look over and analyze the text from Claude and modify any part of the generated text that did not follow the requirements of my pipeline. Additionally, for the code section, I started off by creating the code myself and using Claude as a coding assistant. I would prompt Claude to suggest optimal and improved code. I tested the generated code and implemented it in my code files. Also, tables from Assignment 2 were used, and I used Claude to condense them. I validated and looked over the results.

**Rejected or revised AI output:** I did encounter some AI output that did not work well for me. Claude recommended me to call AI every time for each item. The initial model that was recommended to me was gpt 5.5. However, this approach did not work as the AI did not generate AI text for all the flagged items. I decided to change the model to gpt-4.1-mini after that problem. Some of Claude's tests did fail, so I had to investigate and look into the failures and why they happened. Additionally, when I tried connecting Supabase to my system, I couldn't since the AI gave me bad starter code that I had built on top of it. However, I fixed the issues by looking back in the code and giving AI context of my code to help me solve the issues. I validated my results and ran tests by using my sample CSV files I created and uploading them.

**AI Citations** (examples of prompts used):

- Claude (Anthropic). Accessed 2026-09-23. Prompt: "This is my initial draft. Based on the requirements for the deliverable from the previous PDF, is my draft good. Give me suggestions for improvement." https://claude.ai/
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "I have now attached my completed Assignment 1. Use the cen4010-solution-design skill and the Assignment 2 materials already in this Project. Treat Assignment 1 as the established baseline..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "The current diagram is too dense when rendered... please redesign Section 6 for visual readability..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-05. Prompt: generate a 2–5 sentence justification for a flagged item using only the supplied calculated facts (AA Batteries 4-pack example).
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "update my rules_engine.py so that it reflects my actual rules for my pipeline" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "update my project so that it can incorporate supabase. Give me the skeleton code first" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-28. Prompt: "can you make me a few py files to put in my test folder to test my application. You can do one by one if you want." https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-29. Prompt: "this is my current assignemnt 2 from weeks ago, what needs updating for my project. Tell em step by step" https://claude.ai/
- Claude (Anthropic), Claude Code. Accessed 2026-11-29. Prompt: "condense my functional and nonfunctional requirements. it must match my current pipeline I have built earlier." https://claude.ai/

## References

- Glock, C. H., Syntetos, A. A., & Rekik, Y. (2025). On the measurement of inventory record inaccuracies. _The International Review of Retail, Distribution and Consumer Research_, 1–28. https://doi.org/10.1080/09593969.2025.2608729
- Nichols, M. (2024, December 12). _How retailers can master inventory challenges to achieve operational efficiency in 2025_. National Retail Federation. https://nrf.com/blog/how-retailers-can-master-inventory-challenges-to-achieve-operational-efficiency-in-2025
- Saha, S., & Sethiya, S. (2024, December 4). _It's a record year for holiday shopping—can your retail fulfillment keep up?_ IBM. https://www.ibm.com/think/insights/holiday-shopping-retail-fulfillment
- Blue Link ERP. (n.d.). Disadvantages of low inventory levels. https://www.bluelinkerp.com/blog/disadvantages-low-inventory-levels/
