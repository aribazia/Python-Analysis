# 🛍️ Global E-Commerce Sales Performance Analytics
### *An End-to-End Pipeline built with PostgreSQL, Python, and Automated Business Intelligence (BI) Visualizations*

---

## 📌 Project Overview
This project establishes a complete data analytics and business intelligence pipeline simulating an analytics infrastructure for a global e-commerce retail platform. It bridges custom database design with automated scripting to parse transaction ledgers, extract structural operational metrics, and generate presentation-ready analytical charts. 

By querying raw records inside a core transaction database table (`ecommerce_online_data`), the workflow successfully:
*   **Isolates Real Consumer Activity** from operational log entries, administrative charges, shipping costs, and platform overhead.
*   **Tracks Dynamic Financial Health** by examining monthly revenue generation side-by-side with incoming refund flows.
*   **Calculates Customer Retention Metrics** through multi-month cohort tracking to establish exact lifespan retention rates.
*   **Applies Structural Text Mining (NLP)** via conditional regex logic to dynamically classify and structure unorganized catalog descriptions into high-performing store departments.

---

## 🗂️ Database Schema & Architecture
The underlying queries extract analytics directly from transaction log files mapped inside a core structural database table:

### Table: `ecommerce_online_data`
| Column | Data Type | Description |
| :--- | :--- | :--- |
| **`InvoiceNo`** | `VARCHAR` / `TEXT` | Unique transactional checkout identifier. |
| **`StockCode`** | `VARCHAR` | Unique alphanumeric identifier assigned to individual product designs. |
| **`Description`**| `TEXT` | Alpha catalog text item name utilized for dynamic product categorizations. |
| **`Quantity`** | `INTEGER` | Volume item counts per checkout line-item. *(Negative metrics indicate returned stock)*. |
| **`InvoiceDate`**| `TIMESTAMP` | Chronological date and hour values logging checkout completion. |
| **`UnitPrice`** | `NUMERIC` | Individual product item monetary cost. |
| **`CustomerID`** | `VARCHAR` | Anonymized unique user identifiers. *(Default tag `99999` flags guest checkout actions)*. |
| **`Country`** | `VARCHAR` | Geographic market origin where the purchase request was finalized. |

---

## 🔍 Targeted Business Queries

The SQL pipeline progressively parses raw logs into distinct business intelligence streams:

### 1. High-Level Financial Performance Summary
Calculates aggregate health metrics across normal item transactions by explicitly stripping out shipping adjustments and overhead metrics (e.g., POST, Bank Charges, Amazon Fees).
```sql
SELECT
    ROUND(SUM(Quantity * UnitPrice), 2) AS total_sales,
    SUM(Quantity) AS total_units_sold,
    ROUND(SUM(Quantity * UnitPrice * 0.40), 2) AS estimated_total_profit
FROM ecommerce_online_data
WHERE Quantity > 0
  AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE');