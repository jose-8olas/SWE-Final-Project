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
