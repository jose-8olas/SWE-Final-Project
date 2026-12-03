# Low-Stock Detection Pipeline

**Date:** 11/28/2026

**Author:** Jose Olascoaga (jolascoaga2022@fau.edu)

**Course:** CEN 5035-042 Principles of Software Engineering

**Assignment:** Final Project — Updated Solution Design Report (originally Assignment 2: Solution Architecture and Design)

Note: This report updates my Assignment 1 and Assignment 2 work to match the prototype I implemented. Sections 1–5 describe the problem and requirements and are mostly unchanged. Sections 6–8 now show where the implementation differs from my original design. Sections 9–12 are new: planned vs. implemented, implementation summary, validation evidence, and observed behavior.

---

## 1. Executive Summary

Retail businesses depend on accurate, timely inventory tracking to avoid stockouts and lost sales. Currently, authorized inventory employees check inventory records manually to determine when items need to be reordered. This manual review is very inconsistent. Items that decrease in stock quickly can go unnoticed for days, resulting in delayed deliveries of stock, lost sales, and customers turning to competitors. I identified this problem through observation of common retail inventory workflows, where inventory decisions rely on manual spreadsheet or system checks rather than proactive monitoring.

I propose the Low-Stock Detection Pipeline, an AI-enabled system that analyzes uploaded inventory data such as stock levels, sales, and profit to automatically flag items that meet a low-stock condition and generate reorder recommendations with supporting justification. A fixed stock-count threshold is not sufficient on its own — two products with identical stock levels have very different urgency depending on how quickly each one sells, so the system evaluates stock relative to sales velocity and other available factors rather than a single static number. It is the Store Manager's responsibility to approve, reject, or modify every recommendation before ordering more products. This system will not automatically place orders. Instead, it will only serve as a low-stock inventory advisor to store managers.

**Scope:** This report defines requirements for the first capability — inventory analysis and recommendation generation from uploaded data. Automated ordering, supplier integration, and real-time point-of-sale syncing are out of scope for this phase.

**Major constraints:** The system relies on data manually uploaded by staff (CSV) rather than a live inventory. Recommendation quality depends on the data that is available. Also, all reorder decisions fall under Store Manager's authority.

**Decision this baseline supports:** Whether the proposed pipeline's inputs, outputs, and review workflow are sufficient to move into a first prototype focused on the upload → analysis → recommendation → review loop.

**Data:** This analysis will use synthetic inventory data modeled on typical retail CSV exports, including stock quantity, sales, and profits. No suitable real-store data has been found as of now.

**Proposed Approach**: The Low-Stock Detection Pipeline goes beyond a basic low-stock alert by evaluating stock levels, sales velocity, and other available information rather than relying only on a simple threshold. For example, if an item is considered low-stock when it has 10 units remaining, items that decrease in stock quickly risk going out of stock for several days. Reorders for merchandise can take days or weeks. Having a pipeline that distinguishes between products that have the same stock level but different levels of urgency is crucial for businesses and retailers.

The pipeline also handles incomplete inventory data by identifying missing information. When optional data such as profit is unavailable, the system can still generate a recommendation using the required inventory data. When key data such as item name, current stock, or 30-day sales is missing or invalid, the system states that a reliable recommendation cannot be calculated. Finally, the system is designed as a human-reviewed decision-support tool, not an autonomous ordering system. Store Managers can approve, reject, or modify recommendations and retain final authority over purchasing decisions.

**Alternative Approaches**: A basic fixed-threshold alert could identify products below a predetermined stock level, while a fully automated system could place orders without human review. The proposed pipeline takes a middle approach by considering sales velocity and other available information to generate explainable recommendations while keeping the final inventory decision with the Store Manager.

**Proposed Architecture**: The Low-Stock Detection Pipeline primarily follows the Decision Intelligence Agentic AI Pipeline architecture from the Guide to Canonical Architectures Document. The proposed pipeline will be able to analyze uploaded data and generate a recommendation with reasoning. Additionally, the Store Manager reviews the recommendation and may approve, reject, or modify it. The pipeline will not place orders for users. Also, the pipeline follows some aspects of the Data Intelligence Agentic AI Pipeline architecture because it analyzes uploaded data, such as sales, profit, and stock quantity. However, one important distinction is that the decision to order more inventory lies with the Store Manager. Outside factors, such as holiday weeks or promotions, affect the final decision.

---

## 2. Problem Scenario

Retail stores must continuously track inventory to ensure products remain available for customers. Currently, Authorized Inventory Employees check inventory records to determine how much stock remains for each product. As customers purchase items, stock levels decrease, and Authorized Inventory Employees must monitor whether products should be flagged for reorder based primarily on current stock and sales velocity.

This manual review process is inconsistent. Because checks depend on staff remembering to review records regularly, items meeting a low-stock condition can go unnoticed for days. When a product becomes unavailable, customers who want it cannot purchase it and are likely to buy from a competitor instead. This results in lost sales and can also affect customer loyalty.

A simple fixed stock-count threshold is not, by itself, a signal of urgency. Two products with the same remaining stock can represent very different levels of risk depending on how frequently each one is purchased. For example, an item that does not sell quickly, with 10 units left may not need attention for weeks, while an item that sells out quickly within days, with the same number of units remaining may sell out within a day. A meaningful low-stock condition therefore needs to account for stock level relative to sales velocity (how frequently the product is bought). Profit is shown when available but does not affect the condition.

Additionally, research on retail inventory practices provides a baseline for how inventory is monitored in retail environments. The research article _On the Measurement of Inventory Record Inaccuracies_ describes several inventory-audit methods reported by retailers, including gap scans that may be performed daily or weekly to identify and investigate shelf stockouts and cycle counts that may be performed weekly or monthly for selected products (Glock et al., 2025). These practices demonstrate that inventory monitoring can involve recurring checks of inventory records and physical stock. However, recurring checks may not continuously evaluate the risk associated with fast-moving products.

Therefore, I propose the Low-Stock Detection Pipeline, a system that analyzes inventory records uploaded by an Authorized Inventory Employee and identifies items that meet a low-stock condition based on current stock relative to sales velocity, rather than a single fixed threshold. The pipeline evaluates the available data and generates a reorder recommendation along with a justification citing the specific data used.

The Store Manager reviews every recommendation the pipeline produces. The Store Manager may approve, reject, or modify each recommendation, and is the only stakeholder authorized to act on it. The pipeline does not place orders on its own. This retained human authority ensures that final purchasing decisions, which carry financial risk, remain with a human who can weigh factors the system may not capture, such as an upcoming promotion, product delivery delays, or a seasonal demand shift.

### Stakeholder Summary

| Role                              | Relationship to the System                                                                                              |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| **Authorized Inventory Employee** | Uploads inventory data.                                                                                                 |
| **Low-Stock Detection Pipeline**  | Analyzes uploaded data and identifies potential low-stock items. It also generates recommendations with justifications. |
| **Store Manager**                 | Approves, rejects, or modifies recommendations.                                                                         |
| **Customers**                     | Affected stakeholder when products run out                                                                              |

---

### 2.1 Proof of Demand

**Who Cares?** The target-user group for this system is retail store operations staff — specifically Store Managers and other Authorized Inventory Employees at small-to-midsize retail stores or warehouse locations who currently rely on manual inventory checks. I discussed the inventory-management problem with my cousin, who has previous retail experience at a local store. My uncle has more experience in this area as he currently works at a supermarket. He described inventory tracking as a significant responsibility because employees must continually monitor product availability and stock levels. It was mentioned that stock checks are held every week by employees in charge for overseeing inventory. Additionally, items can go out of stock quickly during holidays or promotions. This indicates that some products may be missed as customers tend to purchase more during these periods. Inventory checks require employees to monitor stock levels as well as take into account the demand of certain products. Sometimes, the current store's system may reflect that there are items in-stock, but in reality there are no products left. This problem matters to retail stores because missed reorder windows can translate directly into lost sales and, for a manager, accountability for stock availability on the sales floor. Reducing the amount of manual monitoring required for low-stock items could help Store Managers save time and potentially prevent losses in profit.

**Proof of Demand:** For this section, no direct contact was made with a major retailer or organization to investigate this problem further. Instead, the discussions with my cousin and uncle provided informal supporting evidence based on their retail experience. After those discussions, I identified certain issues with existing workflows. These issues include the need to monitor stock levels, the risk of stockouts due to high product demand, and the possibility that inventory records do not reflect actual stock levels.

Additionally, I reviewed publicly available retail operations guidance and industry reports. For example, the National Retail Federation (Nichols, 2024) reports that retailers continue to face significant challenges from inventory shortages and stockouts. These shortages can lead to lost sales, customer frustration, and reduced operational efficiency, demonstrating the importance of monitoring inventory levels and identifying potential stockout risks. IBM also explains why retailers must prepare for holiday shopping. Retailers face several risks, including low inventory levels and increases in customer demand and order volume. Inventory information may not accurately reflect the actual availability of products, which can eventually result in products being unavailable. This would lead to unavailability for customers, order cancellations, and potential lost sales, especially during the holiday season (Saha & Sethiya, 2024). This external evidence supports the relevance of the problem and aligns with the workflow described in this report. These discussions and industry sources support the relevance of the inventory-monitoring problem, but they do not establish that the proposed pipeline has been validated by a target retailer. The project will demonstrate how inventory data can be used to identify low-stock conditions and support more informed inventory management decisions. Testing with synthetic data will provide an initial evaluation of the pipeline, while real-world implementation and feedback from retail users can be explored in future work.

---

## 3. Scenario Reference Diagram

### 3.1 Current Workflow

<div align="center">
<div style="max-width: 400px; margin: 0 auto;">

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

Today, checks depend on staff remembering to review records, so fast-moving items can be missed between checks (Section 2).

### 3.2 Proposed Workflow

The proposed workflow is shown below.

<div align="center">
<div style="max-width: 400px; margin: 0 auto;">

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

| Step                                         | Detail                                                                         |
| -------------------------------------------- | ------------------------------------------------------------------------------ |
| Authorized Inventory Employee                | Trigger — uploads inventory data manually                                      |
| Upload inventory CSV                         | Manual data source; no live inventory feed                                     |
| AI reorder pipeline                          | The pipeline receives uploaded data for processing                             |
| Analyze available data                       | Evaluates stock relative to sales velocity; profit is displayed when available |
| Meets low-stock condition?                   | Based on stock relative to sales velocity, not a fixed number                  |
| No action needed                             | No recommendation generated for that item                                      |
| Recommendation generated                     | Includes justification and cited data source                                   |
| Store Manager review                         | Approve, reject, or modify                                                     |
| Store Manager decides whether to place order | Human-only action — the system cannot place orders                             |

_Legend: blue/purple = human roles, teal = AI system processing, gray = decision/endpoint._

The diagram shows the proposed workflow for the Low-Stock Detection Pipeline:

An Authorized Inventory Employee uploads an inventory document (CSV). Then, the pipeline analyzes the available data (stock and sales velocity, with profit displayed when provided) and evaluates whether each item meets a low-stock condition based on stock relative to sales velocity, rather than a single fixed number. If not, no recommendation is generated for that item. If yes, a recommendation is generated with a justification citing the specific data used. The Store Manager reviews the recommendation and may approve, reject, or modify it. The Store Manager's decision determines whether an order is placed.

---

## 4. Functional Requirements and Validation Questions

| Requirement ID | Priority | Functional Requirement                                                                                                                                                                                                                                                                                                                                                                                | Source / Rationale                                                                                                                | Validation Question                                                                                         | Expected Evidence or Test Result                                                                                                                                                                                                                                                                 |
| -------------- | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| FR-01          | High     | The system shall allow an Authorized Inventory Employee or Store Manager to upload inventory data in CSV format. PDF upload is out of scope for the prototype (future work).                                                                                                                                                                                                                          | Inventory employees need to provide the data required to begin the analysis workflow.                                             | Does the system accept and successfully parse a valid CSV upload?                                           | A test file with 50 SKUs is uploaded; all 50 rows appear correctly in the parsed inventory table.                                                                                                                                                                                                |
| FR-02          | High     | The system shall analyze uploaded inventory data, including stock quantity, units sold in the last 30 days, and profit margin, when available.                                                                                                                                                                                                                                                        | The pipeline needs available inventory information to evaluate low-stock conditions.                                              | Does the system extract and use available fields such as stock, sales velocity, and profit in its analysis? | The analysis output references specific values matching the uploaded file.                                                                                                                                                                                                                       |
| FR-03          | High     | The Rules Engine shall identify items that meet a low-stock condition when days of stock left (current stock ÷ average daily sales over the last 30 days) is 7 days or fewer. Profit margin, when available, is displayed with the recommendation and does not affect the low-stock flag.                                                                                                             | The proposed solution is intended to identify low-stock items using more than a fixed stock-count threshold.                      | Does the system correctly flag items whose stock is low relative to how quickly they sell?                  | A fast-selling and slow-selling item with the same stock count produces different low-stock results based on sales velocity.                                                                                                                                                                     |
| FR-04          | High     | The system shall generate a reorder recommendation for each flagged low-stock item.                                                                                                                                                                                                                                                                                                                   | Store Managers need a proposed action after an item is identified as low stock.                                                   | Does the system produce a recommendation for each flagged item?                                             | Each flagged item receives a corresponding reorder recommendation.                                                                                                                                                                                                                               |
| FR-05          | High     | The system shall use an AI language model to generate a 2–5 sentence justification for each valid recommendation, citing the calculated data used to produce the recommendation, or a predefined template when the AI response fails validation or times out.                                                                                                                                         | Store Managers need supporting information to understand why a recommendation was generated.                                      | Does each recommendation include a reason referencing uploaded data?                                        | Each recommendation includes relevant data supporting the recommendation.                                                                                                                                                                                                                        |
| FR-06          | High     | The system shall allow a Store Manager to approve, reject, or modify each recommendation before any action is taken.                                                                                                                                                                                                                                                                                  | The Store Manager retains authority over the final reorder decision.                                                              | Can the Store Manager approve, reject, or modify a recommendation and have the change recorded?             | Test recommendations are approved, rejected, and modified, with the resulting statuses correctly saved.                                                                                                                                                                                          |
| FR-07          | Medium   | The system shall identify missing or incomplete fields and note them to the user. When optional data such as profit is missing, the system shall still generate a recommendation using the required data. When item name, current stock, or 30-day units sold is missing or invalid, the system shall state that a reliable recommendation cannot be calculated and identify the missing information. | Recommendations may still be useful when some information is unavailable, but the user needs to know what information is missing. | Does the system distinguish between optional missing data and missing required data?                        | A file with missing profit data produces recommendations using available required data and notes the missing profit information. A file with missing or invalid item name, current stock, or 30-day units sold produces an insufficient-data message and does not generate an AI recommendation. |
| FR-08          | High     | The system shall calculate a recommended reorder quantity for each flagged item with valid calculated sales and stock data as max(0, average daily sales × 14 − current stock), rounded up to the next whole unit. Items with zero sales and zero stock shall be flagged for Store Manager review, with the quantity determined by the Store Manager.                                                 | Store Managers need a proposed quantity to support inventory decisions.                                                           | Does each flagged item show the correct reorder quantity?                                                   | Test items produce quantities matching the formula (e.g., 13.33 rounds up to 14).                                                                                                                                                                                                                |

---

## 5. Non-Functional Requirements

| Requirement ID | Priority | Category                                        | Measurable Requirement                                                                                                                                            | Source / Rationale                                                                                                                 |
| -------------- | -------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| NFR-01         | Medium   | Response Time                                   | For an uploaded CSV of up to 50 items, the system shall generate all recommendations within 20 seconds of a successful upload, verified by a timed test           | Store Managers need recommendations in a timely way, but the workflow is based on uploaded files rather than real-time monitoring. |
| NFR-02         | High     | Security                                        | The system shall require role-based authentication; only users with a Store Manager role or Authorized Inventory Employee role may upload or view inventory data. | Inventory, sales, and profit data are business-sensitive and should only be visible to authorized roles.                           |
| NFR-03         | High     | AI-Assisted Operating Conditions / Data Quality | The system shall clearly indicate when a recommendation was generated using incomplete inventory data and identify the unavailable fields to the user.            | Users need to know when a recommendation is based on incomplete data so they can judge how much to rely on it.                     |
| NFR-04         | High     | Retained Human Authority                        | The system shall not place, transmit, or finalize any order. All reorder actions require explicit Store Manager approval before occurring outside the system.     | Purchasing decisions carry financial risk, so the system supports the decision but does not make it.                               |
| NFR-05         | Medium   | Readability                                     | The system shall display each recommendation with the item name, current stock level, recommended reorder quantity, and a two- to five-sentence justification.    | Store Managers need to understand a recommendation quickly in order to act on it.                                                  |
| NFR-06         | Medium   | Review Status                                   | The system shall label every recommendation with exactly one status: approved, pending review, rejected, or modified.                                             | Tracking review status supports the Store Manager's review workflow.                                                               |
| NFR-07         | High     | Source Traceability                             | Each recommendation shall reference the specific uploaded file name and row(s) of data used to generate it.                                                       | Store Managers need to verify which data produced a recommendation.                                                                |
| NFR-08         | Medium   | Privacy                                         | The system shall not display supplier cost data or any field marked confidential to users without Store Manager-level access.                                     | Supplier cost and confidential fields should be limited to Store Manager-level access.                                             |

## 6. Solution Architecture

### 6.1 Overview

The Low-Stock Detection Pipeline uses a Decision Intelligence architecture, with some Data Intelligence elements such as CSV input. The implemented pipeline has three main parts:

1. Rules Engine: calculates average daily sales, days of stock left, the low-stock flag, and the reorder quantity. Only these rules decide those numbers.
2. AI component: OpenAI writes a 2–5 sentence explanation for each flagged item, using only the calculated facts (the model name is set in a `.env` file; I used `gpt-4.1-mini`). The calls run in parallel within a 15-second limit, and every answer is checked. If a call fails, is too slow, or fails the check, the predefined template is used instead.
3. Review: the Store Manager approves, rejects, or modifies each recommendation, and every decision is written to a review log. The system never places orders.

A login with two roles (Store Manager and Inventory Employee) controls access, and every permission check is written to an access log.

The prototype uses Python, CSV files, in-memory data, and one external LLM API (OpenAI). Data is kept in memory, so it is lost when the program ends.

<img src="figure-6-1-architecture.png" alt="Figure 6.1 Solution Architecture" width="500">

**Figure 6.1:** Solution architecture of the implemented prototype. Numbered boxes are components, purple boxes are people, dashed boxes are external, and the orange path handles insufficient-data items. The Store Manager may also upload CSV files (not drawn).

### 6.2 How It Works

| Step | Process                                                                                                                                                                             |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | The user logs in. The role (Store Manager or Inventory Employee) decides what the user may do.                                                                                      |
| 2    | The user uploads a CSV file after a permission check. Data-quality problems are recorded rather than silently corrected.                                                            |
| 3    | Rows are stored with the upload ID, file name, and row number for traceability, including rows with data problems.                                                                  |
| 4    | The Rules Engine calculates average daily sales, days of stock, and reorder quantity. Items with 7 or fewer days of stock are flagged.                                              |
| 5    | Flagged items with sufficient data are sent to the AI service, in parallel, to generate a 2–5 sentence explanation. AI does not determine the low-stock status or reorder quantity. |
| 6    | Each explanation is checked. Invalid, failed, or slow AI responses use a predefined template, and the recommendation records whether its text came from the AI or the template.     |
| 7    | The recommendation is saved with a **Pending review** status.                                                                                                                       |
| 8    | The Store Manager approves, rejects, or modifies the recommendation. Any modification requires a reason, and every decision is added to the review log.                             |

Items missing required data receive an insufficient-data message and skip the AI. Every permission check is written to the access log.

### 6.3 Components

| #   | Component           | Purpose                                                     | Inputs → Outputs                                  | Module                              |
| --- | ------------------- | ----------------------------------------------------------- | ------------------------------------------------- | ----------------------------------- |
| 1   | Upload & Intake     | Accept CSV files and record data problems                   | CSV file → stored rows + data issues              | `csv_handler.py`                    |
| 2   | Inventory Data      | Hold uploaded rows and traceability information in memory   | Rows → rows for the Rules Engine (read-only)      | `csv_handler.py`, `main.py`         |
| 3   | Rules Engine        | Calculate stock days, low-stock flags, and reorder quantity | Rows → ItemFacts (flag, quantity, missing fields) | `rules_engine.py`                   |
| 4   | AI Justification    | Generate explanations from calculated facts                 | ItemFacts → draft explanation                     | `justification.py`, `llm_client.py` |
| 5   | Justification Check | Validate AI output or use a template                        | Draft + ItemFacts → checked recommendation        | `justification.py`                  |
| 6   | Recommendations     | Store recommendations and review status                     | Recommendation → stored, status tracked           | `recommendation.py`                 |
| 7   | Review Workbench    | Allow the Store Manager to make decisions and keep the log  | Manager action → decision + review log entry      | `review.py`, `review_cli.py`        |
| 8   | Access Control      | Login, user roles, permission checks, and the access log    | User + action → allow / deny + access log entry   | `access.py`                         |

### 6.4 Built-In Controls

| Control                    | Purpose                                                                                                                  |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Role and data access       | Restrict actions and confidential fields based on user role; supplier cost is hidden from employees                      |
| Access log                 | Record every permission check as allowed or denied                                                                       |
| Data validation            | Report missing or invalid data without guessing values                                                                   |
| Rules control numbers      | Only deterministic rules can flag items or calculate quantities                                                          |
| Minimal AI data            | Send only necessary calculated facts for flagged items; supplier cost is never sent                                      |
| Instructions kept separate | The AI instructions are fixed text and the item data is sent separately, so a CSV item name cannot act as an instruction |
| AI limits                  | Limit AI calls to 5 seconds per item and 15 seconds overall                                                              |
| AI validation              | Require 2–5 sentences that use only supplied numbers and give no ordering instruction                                    |
| Human decision             | Require Store Manager review before a recommendation is finalized; decided items cannot be changed                       |
| No ordering                | The system has no function for placing or transmitting orders                                                            |
| Original data              | Preserve original values, recommendations, and review history                                                            |
| Secrets                    | The API key is read from a `.env` file that is never committed, and error messages show only the error type              |

### 6.5 Alternatives Considered

| Alternative                             | Reason Not Chosen                                                                                                                                                                                                                                                                                                            |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fixed stock-count alert                 | Does not account for how quickly an item sells                                                                                                                                                                                                                                                                               |
| Automated ordering                      | Removes the required Store Manager decision                                                                                                                                                                                                                                                                                  |
| Data Intelligence as main pattern       | Does not fully represent the human decision workflow                                                                                                                                                                                                                                                                         |
| AI decides everything                   | Makes numerical decisions less predictable and harder to validate                                                                                                                                                                                                                                                            |
| Calling the AI one item at a time       | Tried first. With the 15-second total limit, only 9 to 12 of the 25 flagged items got an AI explanation and the rest used the template. Making the calls in parallel fixed this.                                                                                                                                             |
| Database storage (for example SQLite)   | Rejected in Assignment 2 to keep the prototype simple. Data stays in memory, so saving results between sessions is future work.                                                                                                                                                                                              |
| Existing inventory/POS low-stock alerts | Existing systems may already support reorder levels, sales trends, and inventory-based replenishment, so these capabilities are not unique to the proposed system. The prototype focuses on combining sales-velocity calculations, traceable recommendations, AI-generated explanations, and mandatory Store Manager review. |

**What makes this approach different:** Unlike a basic fixed-stock alert, this pipeline flags items by days of stock left based on recent sales velocity, so fast- and slow-selling items with the same stock are treated differently. The main distinction of this pipeline is its combination of sales-velocity calculations, AI-generated explanations based on calculated facts, traceability to the uploaded inventory data, and Store Manager review before any order is placed. Existing inventory software can also consider past sales trends and inventory levels to help keep products in stock (Blue Link ERP, n.d.). However, this pipeline is different. It uses a Rules Engine to calculate average daily sales, days of stock remaining, and the reorder recommendation. AI is used only to explain the results in a clear and concise way in just 2-5 sentences. The Store Manager is responsible for making the final decision to approve, reject, or modify the recommendation as they deem appropriate.

**Why AI:** AI is not required to calculate low-stock status or reorder quantities; deterministic rules do that so the numbers stay predictable and testable. The AI is there to make each result easier for a Store Manager to read, by writing an item-specific explanation from the calculated facts. Every explanation is checked, and the predefined template is used when the AI fails or its text is rejected. Each recommendation records whether its text came from the AI or the template. In my final run on the 100-item synthetic file, all 25 recommendations with a justification received an AI text that passed the check, while earlier runs that called the AI one item at a time ran out of time and used the template for 13 to 16 items. Whether the AI text is actually clearer than the template for Store Managers has not been tested with real users, so that benefit remains unproven.

**Example: AI explanation vs. template (illustrative synthetic item).** Both were produced from the same calculated facts: item = AA Batteries 4-pack, current stock = 10, units sold in 30 days = 90, average daily sales = 3.0, days of stock left = 3.3, low-stock threshold = 7 days, reorder quantity = 32, target cover = 14 days, profit = missing.

| Source   | Explanation shown to the Store Manager                                                                                                                                                                                                                                                                                                                                                                                                                             |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Template | "AA Batteries 4-pack has 10 units left and sells about 3.0 per day, so about 3.3 days of stock remain. A reorder of 32 units would cover about 14 days." + "Profit data was not provided."                                                                                                                                                                                                                                                                         |
| AI       | "AA Batteries 4-pack is close to running out: only 10 units remain, and it has been selling about 3.0 units per day over the last 30 days, which leaves roughly 3.3 days of stock. That is well under the 7-day low-stock threshold, so this item was flagged. A reorder of 32 units would bring coverage to about 14 days at the current sales rate. Profit margin was not included in the upload, so this recommendation is based on stock and sales data only." |

The AI version gives more context about why the item was flagged and how the missing profit data affects the recommendation, while using only the supplied facts. The template gives the same core facts in a fixed format. This example is only an illustration: I generated the AI text with Claude (Anthropic) on 2026-10-05, before the prototype existed. The prototype uses OpenAI, and real outputs from my runs are shown in Section 11.

## 7. Solution Design

The prototype is a Python pipeline that uses CSV files as input, a Rules Engine for calculations, and the OpenAI API for explanations. It replaces the store’s current manual inventory checks with the following workflow:

1. The user logs in and uploads a CSV file.
2. The Rules Engine performs the calculations.
3. AI writes the recommendation explanation, which is checked (a template is used if the AI fails or the check fails).
4. The Store Manager reviews each recommendation.

### 7.1 Interfaces

The IDs are from Assignment 2. The last column shows what each one became in the code.

| ID   | Planned function         | Purpose                                                     | Implemented as                                                                                                |
| ---- | ------------------------ | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| I-01 | `upload_inventory_file`  | Upload and begin processing a CSV                           | `load_inventory` (`csv_handler.py`), called after `require(user, "upload")`                                   |
| I-02 | `store_uploaded_rows`    | Store uploaded rows and data issues                         | No separate function. `load_inventory` returns the rows with their issues and `main.py` keeps them in memory. |
| I-03 | `get_item_rows`          | Retrieve inventory data                                     | `filter_item` (`access.py`), which hides supplier cost from the employee role                                 |
| I-04 | `request_justification`  | Send calculated facts for AI explanation                    | `justify_many` and `build_facts` (`justification.py`)                                                         |
| I-05 | `generate_text`          | Call the external LLM API                                   | `make_openai_llm` and `load_llm` (`llm_client.py`)                                                            |
| I-06 | `check_justification`    | Validate the generated explanation                          | `check_justification` (`justification.py`)                                                                    |
| I-07 | `create_recommendation`  | Create a pending recommendation from rule-calculated values | `create_recommendation` (`recommendation.py`)                                                                 |
| I-08 | `list_recommendations`   | Display recommendations for review                          | `run_review_session` and `show_review_summary` (`review_cli.py`)                                              |
| I-09 | `submit_review_decision` | Record the Store Manager's decision                         | `review_recommendation` (`review.py`)                                                                         |
| I-10 | `authorize`              | Check user permissions                                      | `can` and `require` (`access.py`)                                                                             |
| I-11 | `send_insufficient_item` | Handle items that lack required data                        | No separate function. `main.py` builds the insufficient-data message and skips the AI.                        |

The Rules Engine itself is `calculate_inventory_metrics` (`rules_engine.py`).

### 7.2 Processing Rules

| Rule                | Definition                                                                                                                                                                                                                         |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Average daily sales | `units_sold_30d / 30`                                                                                                                                                                                                              |
| Days of stock       | `current_stock / average_daily_sales` when average daily sales is greater than zero                                                                                                                                                |
| Low-stock           | Flag items with `days_left <= 7`                                                                                                                                                                                                   |
| Reorder quantity    | `ceil(max(0, average_daily_sales * 14 - current_stock))`                                                                                                                                                                           |
| Zero sales          | If sales are zero and stock is positive, treat stock duration as unlimited and do not flag the item. If sales and stock are both zero, flag the item for review and leave the reorder quantity for the Store Manager to determine. |
| Insufficient data   | Missing or invalid item name, stock, or sales; skip AI                                                                                                                                                                             |
| Profit              | Display only; does not affect the low-stock flag or quantity                                                                                                                                                                       |

For simplicity, the pipeline uses the following assumptions. First, deliveries are assumed to take seven days or less. Additionally, the reorder quantity is calculated to provide approximately 14 days (two weeks) of stock. The pipeline does not track supplier delivery times. Therefore, the Store Manager is responsible for tracking supplier delivery times and adjusting recommendations accordingly.

The seven-day low-stock threshold and the 14-day reorder target are just initial prototype parameters for making the project simple and testable. They were only tested on synthetic data. Testing them on realistic inventory scenarios is future work.

Required CSV fields are `item_name`, `current_stock`, and `units_sold_30d`. Profit and supplier cost are optional.

The Rules Engine determines low-stock status and reorder quantity. The AI component does not change these calculated values and is used only to generate the supporting explanation.

For example, an item with 6 days of stock remaining is flagged. An item with zero sales and positive current stock is not flagged because its calculated stock duration is treated as unlimited. An item with zero sales and zero current stock is flagged for review. When both sales and stock are zero, the item is flagged for review, but the system does not calculate a positive reorder quantity automatically. The Store Manager must determine the appropriate quantity after reviewing the item.

| Scenario (illustrative)    | Stock | Units sold (30 days) | Result                                |
| -------------------------- | ----- | -------------------- | ------------------------------------- |
| Fast seller                | 10    | 90                   | 3.3 days left → flagged, reorder 32   |
| Slow seller, same stock    | 10    | 6                    | 50 days left → not flagged            |
| Moderate seller (rounding) | 10    | 50                   | 6 days left → flagged, reorder 14     |
| Missing 30-day sales       | 10    | —                    | Insufficient-data message; AI skipped |

### 7.3 Data and Review Rules

- Only calculated facts for flagged items are sent to the AI; raw inventory rows and supplier cost are not sent.
- AI has a 5-second per-item and 15-second total limit. The calls run in parallel so that many items fit in the 15 seconds.
- The AI instructions are fixed text and the item facts are sent separately as data, so an item name in the CSV cannot act as an instruction.
- AI responses must contain 2–5 sentences, use only the supplied numbers, state the days left and the reorder quantity, and avoid ordering instructions.
- Each recommendation records whether its text came from the AI or the template.
- Failed or invalid AI responses for flagged items with valid calculated stock days and reorder quantities use the predefined fallback template. Items flagged for review because both sales and stock are zero skip AI generation and the standard fallback template because a reliable reorder quantity cannot be calculated automatically.
- Modifications require the Store Manager to provide a reason and a whole-number quantity of at least 1.
- A decided recommendation (approved, rejected, or modified) is locked and cannot be reviewed again.
- When a Store Manager modifies a recommendation, the system records the revised quantity and reason, preserves the original recommended quantity and justification, and marks the item as Modified.
- The system does not place an order; recommendations remain subject to Store Manager review and approval.
- Items with missing or invalid required fields are marked as Insufficient Data and excluded from recommendation calculations until the data is corrected.
- Each upload gets its own upload ID, so recommendations can be traced to the file, row, and upload date.
- The system has no ordering function.
- The system enforces role-based access control: Authorized Inventory Employees can upload and view permitted inventory data but cannot approve, reject, or modify recommendations.
- Store Managers can approve, reject, or modify recommendations and access confidential fields, including supplier cost data.
- Unauthorized actions are denied, and permissions are checked before protected actions are performed. Every check is written to an access log as allowed or denied.

#### Fallback Template

> "{item} has {stock} units left and sells about {avg} per day, so about {days} days of stock remain. A reorder of {qty} units would cover about 14 days."

If profit is missing, a brief note saying so is appended.

#### Insufficient-Data Template

> "A reliable recommendation cannot be calculated for {item}." followed by the data problems found in that row.

### 7.4 Error Handling

| Problem                    | Response                                                                                                                                                                                                                   |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Invalid or unreadable CSV  | Report that no usable data was found.                                                                                                                                                                                      |
| Missing required value     | Record the issue and use the insufficient-data path.                                                                                                                                                                       |
| Zero sales                 | If sales are zero and stock is positive, do not flag the item. If both sales and stock are zero, flag the item for Store Manager review without calculating an automatic reorder quantity or generating an AI explanation. |
| Missing profit             | Continue and note that profit is unavailable.                                                                                                                                                                              |
| AI error or timeout        | Use the fallback template only for flagged items with valid calculated stock days and reorder quantities.                                                                                                                  |
| AI exceeds 15-second limit | Remaining eligible flagged items with valid calculated stock days and reorder quantities use the fallback template.                                                                                                        |
| Invalid AI explanation     | Use the fallback template for flagged items with valid calculated stock days and reorder quantities.                                                                                                                       |
| Unauthorized action        | Deny the action, display an access-denied message, and record it in the access log.                                                                                                                                        |
| Already-decided item       | Reject the new review action.                                                                                                                                                                                              |
| Modify without reason      | Reject the modification.                                                                                                                                                                                                   |
| Invalid modified quantity  | Reject the modification (the quantity must be a whole number of at least 1).                                                                                                                                               |
| Missing OpenAI key         | Run without AI. Every flagged item uses the fallback template and the user is told why.                                                                                                                                    |
| Three failed logins        | Stop the program.                                                                                                                                                                                                          |
| Stock data may be outdated | Show the upload date with each recommendation; the Store Manager verifies stock before ordering.                                                                                                                           |

### 7.5 Information Flow

CSV → InventoryRow → Rules Engine → Low-Stock Decision + Reorder Quantity → AI Explanation or Template → Recommendation → Store Manager Decision → Review Log

In the code, these records are plain Python dictionaries, not separate classes.

- **InventoryRow:** one uploaded CSV row with its upload ID, file name, and row number.
- **ItemFacts:** the Rules Engine's calculated values (average daily sales, days of stock, flag, reorder quantity, missing fields).
- **Recommendation:** the facts, justification (AI or template), source reference, status, original quantity, and any modified quantity and reason.
- **ReviewLogEntry:** each Store Manager decision with old and new status, reason, reviewer, and time.

The system has four possible review statuses. These are Pending Review, Approved, Rejected, and Modified. The system also retains the upload ID, file name, and row information for each recommendation to support traceability.

## 8. Implementation Guidelines

**Scope:** Python + CSV, in-memory data, the OpenAI API, and a login with two fixed demo accounts (Store Manager and Inventory Employee).

**Out of scope:** PDF upload, database storage, outside integrations, automated ordering, export, and real user account management. The demo accounts are for the prototype only.

### 8.1 Implementation Order

The non-AI portion was built and tested before adding the AI component.

1. Build CSV intake (plain Python dictionaries, no dataclasses).
2. Implement inventory storage and validation.
3. Implement the Rules Engine.
4. Add templates and recommendation storage.
5. Implement role-based access control and privacy checks.
6. Add Store Manager review functionality.
7. Add AI and LLM integration.
8. Run full timing and validation tests.

**Dependencies:** Each step depends on the one before it. The Rules Engine needs stored rows, and the AI step needs the Rules Engine and Justification Check.

**Validation priorities:** (1) rule calculations, (2) human authority and traceability, (3) missing-data handling, (4) roles and privacy, (5) AI output and timing.

### 8.2 Tests

The tests are written with pytest and run with `python -m pytest`. All 130 tests pass. The AI tests use a fake AI function, so they run without an API key or internet. Runs with the real OpenAI API are shown in Section 11.

| Test               | Expected Result                                                                                                                                                        | Test file                                        | Evidence                                                                         |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | -------------------------------------------------------------------------------- |
| T-01: 50-item test | All recommendations for a valid 50-item CSV are generated within 20 seconds.                                                                                           | `test_performance.py`                            | Passes in about 1 second with a simulated AI delay; real AI timing in Section 11 |
| T-02: Rules        | Correct stock-day calculations, flags, and reorder quantities.                                                                                                         | `test_rules_engine.py`                           | Expected vs. actual output                                                       |
| T-03: Data quality | Missing data follows the defined insufficient-data rules.                                                                                                              | `test_csv_handler.py`                            | Test output, data report                                                         |
| T-04: AI           | Invalid or slow AI responses use the fallback template.                                                                                                                | `test_justification.py`, `test_llm_client.py`    | Log showing AI vs. TEMPLATE                                                      |
| T-05: Roles        | Users can only perform permitted actions and view permitted data.                                                                                                      | `test_access.py`                                 | Access log showing allowed and denied actions for each role; screenshots         |
| T-06: Review       | Approve, reject, and modify actions work correctly.                                                                                                                    | `test_review.py`                                 | Review-log printout                                                              |
| T-07: Zero sales   | An item with positive stock and zero sales is not flagged. An item with zero stock and zero sales is flagged for manager review without an automatic reorder quantity. | `test_rules_engine.py`, `test_recommendation.py` | Test output showing both cases                                                   |
| T-08: Invalid data | Negative stock or negative sales values are rejected or marked invalid, and no unreliable recommendation is generated.                                                 | `test_csv_handler.py`                            | Validation output                                                                |
| T-09: AI timeout   | If the AI exceeds its time limit, the system uses the predefined template for eligible flagged items with valid calculations.                                          | `test_justification.py`, `test_performance.py`   | Log showing template fallback                                                    |

### 8.3 Requirement Traceability

(Table unchanged. It still maps each requirement to components, interfaces, and tests. Interfaces now point to the real functions in the 7.1 table, and tests to the files in the 8.2 table.)

### 8.4 AI-Assisted Development

I used GenAI (Claude and ChatGPT) as an assistant. [Edit this list so it is true for you.]

**What it helped with:**

- Code suggestions for the modules
- Synthetic test data (`generate_data.py`)
- Drafting the tests
- Template and prompt wording
- Explaining code and drafting parts of this report

**What I checked, changed, or rejected:**

- I rejected SQLite in Assignment 2 to keep the prototype simple.
- Calling the AI one item at a time did not work within the 15-second limit (only 9 to 12 of 25 items got an AI text). I changed it to parallel calls.
- I did not use the separate Supabase Auth version. The fixed demo accounts are enough for this prototype, and real accounts are future work. [Update if you keep Supabase.]
- I found small problems in the output and noted them as known limitations (for example the template writing "1 units", and occasional AI texts with words stuck together).
- I ran every test myself and reviewed the AI-written text before using it.

I did not put any API key in the code or the repository. The key is in a `.env` file that is not committed.

It is my responsibility to verify AI-generated content, test the implementation, protect sensitive information, and document material AI use.

### 8.5 Changes and Limitations

**Changes from Assignment 1:**

- CSV-only input (PDF parsing is unreliable for a prototype)
- 7-day low-stock rule (makes FR-03 testable)
- Profit is display-only (avoids an unconfirmed business rule)
- Insufficient-data handling (no values are invented)
- Reorder quantity calculation (needed for NFR-05)
- 50-item/20-second performance test (makes NFR-01 measurable)
- Store Manager can also upload (FR-01)

**Changes from Assignment 2:**

- OpenAI is the LLM provider, with the model set in `.env` (`gpt-4.1-mini` in my runs).
- AI calls run in parallel, because one at a time was too slow for the 15-second limit.
- The AI instructions are kept separate from the item data.
- The AI check is stricter: it checks the numbers and the sentence count, and requires the days left and reorder quantity.
- Added a login with two fixed demo accounts and an access log.
- Decided recommendations are locked, and a modification needs a reason and a whole-number quantity.
- Recommendations record whether the text came from the AI or the template.

**Limitations:**

- Data is lost when the session ends because storage is in-memory.
- Testing uses synthetic data, and the AI tests use a fake AI function.
- The 7-day and 14-day values are fixed.
- The demo accounts and passwords are fixed in the code. They are for the prototype only.
- AI texts sometimes have small wording glitches, and I have not tested whether Store Managers find them clearer than the template.
- The 7-day threshold assumes a supplier lead time of 7 days or less; per-item lead times are not modeled.
- Results are only as current as the uploaded CSV; the system cannot detect stock records that differ from actual shelf stock.

**Risks:**

| Risk                                     | Mitigation                                                                                        |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Stock records are outdated or inaccurate | Upload date shown; Store Manager verifies before ordering                                         |
| Supplier lead time is longer than 7 days | The assumption is documented; the Store Manager can adjust the quantity using the Modify function |
| AI explanation is wrong or unclear       | Justification Check; template fallback                                                            |
| Required data is missing                 | Insufficient-data path; no values invented                                                        |

**Open Questions (still open after the prototype):**

- What supplier lead times do real stores experience, and does the 7-day threshold fit them? Not answered. I only tested synthetic data.
- How often would staff upload inventory data in practice? Not answered.
- Will Store Managers find AI explanations clearer than the template? Not tested with real users. Both versions are shown in Section 11.

**LLM provider:** OpenAI, through the Responses API. The model name is read from `.env`.

## 9. Planned vs. Implemented

This section compares what Assignment 2 planned with what I built. "Implemented" means it exists in the code and is covered by a test or an evidence run in Section 11.

| Area              | Planned in Assignment 2                                     | Implemented                                                                                | Difference                                          |
| ----------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------- |
| Input             | CSV upload with validation                                  | `load_inventory` reads the CSV and records data problems                                   | As planned                                          |
| Rules             | Days of stock, 7-day flag, 14-day reorder, zero-sales rules | `calculate_inventory_metrics`                                                              | As planned                                          |
| AI explanation    | LLM provider to be chosen (OpenAI planned)                  | OpenAI Responses API, model set in `.env`                                                  | Provider chosen                                     |
| AI calls          | One call per flagged item, 5 s each, 15 s total             | Parallel calls (8 at a time) inside the same limits                                        | Changed: one at a time was too slow                 |
| AI check          | 2–5 sentences, valid facts                                  | Also checks every number, requires days left and reorder quantity, blocks ordering wording | Stricter                                            |
| Template fallback | Used when the AI fails, is slow, or fails the check         | Same, and each recommendation records `AI` or `TEMPLATE`                                   | As planned, plus the source record                  |
| Manager review    | Approve, reject, modify with a reason                       | `review_recommendation` and the review menu; decided items are locked                      | Added the lock and a quantity check                 |
| Review log        | Old and new status, reason, reviewer, time                  | Kept in memory and printed at the end of a session                                         | As planned                                          |
| Access control    | Two roles, supplier cost hidden from employees              | Login with two fixed demo accounts, `can`/`require`, access log                            | Added the login and the access log                  |
| Storage           | In-memory                                                   | In-memory                                                                                  | As planned. Saving between sessions is future work. |
| Tests             | T-01 to T-09                                                | 130 pytest tests; T-01 uses a simulated AI                                                 | T-01 real timing is shown separately in Section 11  |
| Ordering          | Never                                                       | No function for it exists                                                                  | As planned                                          |

**Not implemented (future work):** real user accounts, saving data between sessions, a web interface, per-item supplier lead times, and a test with real Store Managers.

## 10. Implementation Summary

[Write this part in your own words. Below is a draft to rewrite.]

The prototype is a command-line program written in Python. I start it with `python main.py`, log in, and it reads a CSV file of inventory (by default `data/synthetic_inventory_100.csv`, or a file name I give it). After a permission check, the file is loaded and every row is checked. Rows with missing or invalid stock or sales are kept but marked as insufficient data.

For each valid row the Rules Engine works out the average daily sales, the days of stock left, whether the item is low, and the reorder quantity. Only items with 7 or fewer days left are flagged. For the flagged items, the program sends the calculated facts (never supplier cost) to OpenAI and asks for a short explanation. Each answer is checked. If it fails the check, takes too long, or the call fails, the program uses the template instead.

The Store Manager then goes through the recommendations and approves, rejects, or modifies each one. A modification needs a reason and a new quantity. Every decision goes into the review log. The Inventory Employee can log in and see results, but cannot review and cannot see supplier cost. At the end the program prints the access log.

| Module              | What it does                                                                |
| ------------------- | --------------------------------------------------------------------------- |
| `main.py`           | Runs the whole flow                                                         |
| `csv_handler.py`    | Reads and validates the CSV                                                 |
| `rules_engine.py`   | Calculates days of stock, flag, reorder quantity                            |
| `justification.py`  | Builds the AI request, checks the answer, template fallback, parallel calls |
| `llm_client.py`     | Connects to OpenAI                                                          |
| `recommendation.py` | Creates a recommendation with source row and upload ID                      |
| `review.py`         | Approve, reject, modify, and the review log                                 |
| `review_cli.py`     | The manager's review menu                                                   |
| `access.py`         | Login, roles, permission checks, access log                                 |
| `generate_data.py`  | Makes synthetic test data                                                   |

**How to run it** (full steps are in the README): `pip install -r requirements.txt`, copy `.env.example` to `.env` and add the OpenAI key, run `python main.py`, and run the tests with `python -m pytest`. Demo accounts (prototype only): `manager` / `manager123` and `employee` / `employee123`.

## 11. Validation Evidence

[Fill each row from your saved runs. Do not write results you did not see. Put screenshots or short text outputs under each heading.]

| #   | Run                                   | What to show                                                           | Result (fill in)                      | Tests / requirements |
| --- | ------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------- | -------------------- |
| 1   | `python -m pytest -v`                 | Last lines of the output                                               | 130 passed                            | T-01 to T-09         |
| 2   | Manager run with OpenAI               | Summary of AI vs. template counts, two real AI texts                   | [AI = 25 / TEMPLATE = 0 if confirmed] | T-04, FR-05          |
| 3   | Same run, compared with the template  | One item with its AI text and its template text side by side           | [paste]                               | Section 6.5 question |
| 4   | Manager review                        | Approve one, reject one, modify one (with reason), then the review log | [paste log]                           | T-06, FR-06          |
| 5   | Employee run                          | Review denied, supplier cost not shown, access log with denials        | [paste]                               | T-05, NFR-02         |
| 6   | Run without `OPENAI_API_KEY`          | Message that AI is off, all items use the template                     | [paste]                               | T-04, T-09           |
| 7   | Bad CSV (negative values, empty file) | Insufficient-data messages and the "no usable data" error              | [paste]                               | T-03, T-08           |
| 8   | Zero-sales items                      | One item not flagged, one flagged for manager review with no quantity  | [paste]                               | T-07                 |
| 9   | Real timing of the 100-item file      | Time from start to the review menu                                     | [seconds]                             | T-01, NFR-01         |

For T-01, the pytest test uses a simulated AI delay of 0.3 seconds per call and finished a 50-item file in about 0.9 seconds. That shows the parallel logic works. Row 9 is the real measurement with OpenAI.

**Earlier AI runs (before parallel calls):** with `gpt-5.5` one call at a time, 9 items got AI text and 16 used the template. With `gpt-4.1-mini` one call at a time, 12 got AI text and 13 used the template. With parallel calls, all 25 got AI text. [Confirm these numbers from your terminal history.]

## 12. Observed Behavior, Limitations, and Links

**What worked:**

- The rules gave the expected numbers in all the tests, including the exact 7-day edge case and the zero-sales cases.
- The AI check blocked bad answers and the template filled in without crashing the run.
- Parallel calls fixed the timeout problem seen with one call at a time.
- The Inventory Employee was blocked from review and from supplier cost, and the access log recorded it.

**What did not work or is weak:** [Edit to match what you saw.]

- The one-at-a-time AI version was too slow.
- The template writes "1 units" for a single unit.
- Some AI texts have small wording glitches (words stuck together).
- Data disappears when the program closes.
- The demo accounts are fixed in the code.
- Everything was tested with synthetic data, and I did not test it with a real Store Manager, so I cannot say the explanations help real users.

**Human authority:** The system cannot place orders. Every recommendation stays pending until the Store Manager decides, and the AI never changes a number.

**Next steps:** real accounts (for example Supabase Auth), saving results between sessions, a simple web page, supplier lead times per item, and a short test with a real store manager.

**Links**

- GitHub repository: [add link]
- Demo recording: [add link]
- Run instructions: see `README.md` in the repository, and Section 10.

## Conclusion

The proposed Low-Stock Detection Pipeline is designed to assist Store Managers and Authorized Inventory Employees in identifying potentially low-stock products and reviewing reorder recommendations. This assignment defines the pipeline's workflow, functional requirements, non-functional requirements, and expected outputs. The system provides recommendations and supporting information to assist Store Managers in the decision-making process. Store Managers retain responsibility for approving, rejecting, or modifying recommendations and deciding whether to place an order.

---

## Notes on AI Assistance

**Final Project AI Assistance:** Final Project AI Assistance: For the Final Project I used Claude and OpenAI to help build and test the prototype and to update this report. I started from my own Assignment 2 design and my own first version of the code. Claude helped write and improve the Python modules, the pytest tests, the synthetic data, and the updated report sections, and I ran the code and the tests myself on my computer. I made these decisions myself: using OpenAI, keeping the fixed demo accounts instead of real accounts, keeping the data in memory, and keeping Supabase [out of the project / as an optional extra, depending on your decision]. I changed or rejected several suggestions. Calling the AI one item at a time was too slow for the 15-second limit, so I changed it to parallel calls. I did not use a separate Supabase Auth version Claude built, because the prototype only needs a manager and a few authorized employees. I found small problems in the output, such as the template writing "1 units" and AI texts with words stuck together, and I listed them as limitations. I did not put my API key in the code, the chat, or the repository. I reviewed the report text from Claude and rewrote parts of it in my own words so that it matches what I actually built. Because Claude drafted some of this text, AI-generated wording still appears in places, as in the earlier assignments.

**AI Citations:**
Examples of some AI prompts used.

- Claude (Anthropic). Accessed 2026-09-23. Prompt: "learn the doc in md file and tell me the key factors" Generated using https://claude.ai/.
- Claude (Anthropic). Accessed 2026-09-23. Prompt: "This is my initial draft. Based on the requirements for the deliverable from the previous PDF, is my draft good. Give me suggestions for improvement." Generated using https://claude.ai/.
- Claude (Anthropic). Accessed 2026-09-23. Prompt: "For stock below threshold, we need to take into account profits, sales, stock, and see how frequently the product is bought. Make those changes to the diagram" Generated using https://claude.ai/.
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "I have now attached my completed Assignment 1. Use the `cen4010-solution-design` skill and the Assignment 2 materials already in this Project. Treat Assignment 1 as the established baseline..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "The current diagram is too dense when rendered... please redesign Section 6 for visual readability..."
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-03. Prompt: "hold on look at this and tell me the inconetsones"
- Claude (Anthropic), Claude desktop app. Accessed 2026-10-05. Prompt: generate a 2–5 sentence justification for a flagged item using only the supplied calculated facts (AA Batteries 4-pack example in Section 6.5).

## References

Glock, C. H., Syntetos, A. A., & Rekik, Y. (2025). On the measurement of inventory record inaccuracies. _The International Review of Retail, Distribution and Consumer Research_, 1–28. https://doi.org/10.1080/09593969.2025.2608729

Nichols, M. (2024, December 12). _How retailers can master inventory challenges to achieve operational efficiency in 2025_. National Retail Federation. https://nrf.com/blog/how-retailers-can-master-inventory-challenges-to-achieve-operational-efficiency-in-2025

Saha, S., & Sethiya, S. (2024, December 4). _It's a record year for holiday shopping—can your retail fulfillment keep up?_ IBM. https://www.ibm.com/think/insights/holiday-shopping-retail-fulfillment

Blue Link ERP. (n.d.). Disadvantages of low inventory levels. https://www.bluelinkerp.com/blog/disadvantages-low-inventory-levels/
