# 🛍️ Global E-Commerce Sales Performance Analytics
### *An End-to-End Pipeline built with PostgreSQL, Python, and Automated Business Intelligence (BI) Visualizations*

---

## 📌 Project Overview
This project establishes a complete data analytics and business intelligence pipeline simulating an analytics infrastructure for a global e-commerce retail platform. It bridges custom database design with automated scripting to parse transaction ledgers, extract structural operational metrics, and generate presentation-ready analytical charts. By querying raw records inside a core transaction database table (`ecommerce_online_data`), the workflow successfully isolates real consumer activity from operational log entries, administrative charges, shipping costs, and platform overhead; tracks dynamic financial health by examining monthly revenue generation side-by-side with incoming refund flows; calculates customer retention metrics through multi-month cohort tracking to establish exact lifespan retention rates; and applies structural text mining (NLP) via conditional regex logic to dynamically classify and structure unorganized catalog descriptions into high-performing store departments.

---

## 🗂️ Database Schema & Architecture
The underlying queries extract analytics directly from transaction log files mapped inside a core structural database table:

### Table: `ecommerce_online_data`
| Column | Description |
| :--- | :--- |
| **`InvoiceNo`** | Unique transactional checkout identifier. |
| **`StockCode`** | Unique alphanumeric identifier assigned to individual product designs. |
| **`Description`**| Alpha catalog text item name utilized for dynamic product categorizations. |
| **`Quantity`** | Volume item counts per checkout line-item. *(Negative metrics indicate returned stock)*. |
| **`InvoiceDate`**| Chronological date and hour values logging checkout completion. |
| **`UnitPrice`** | Individual product item monetary cost. |
| **`CustomerID`** | Anonymized unique user identifiers. *(Default tag `99999` flags guest checkout actions)*. |
| **`Country`** | Geographic market origin where the purchase request was finalized. |

---

## 🔍 Targeted Business Queries & Implementations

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
```

### 2. Time-Series Timeline Analysis & Returns Log
Tracks top-line monthly gross growth while monitoring the exact counter-balancing absolute financial drag of item refunds over the calendar lifecycle.
```sql
SELECT 
    DATE_TRUNC('month', InvoiceDate)::DATE AS sales_month,
    SUM(CASE WHEN Quantity > 0 THEN Quantity * UnitPrice ELSE 0 END) AS pure_sales,
    ABS(SUM(CASE WHEN Quantity < 0 THEN Quantity * UnitPrice ELSE 0 END)) AS total_refunds
FROM ecommerce_online_data
WHERE StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
GROUP BY 1 ORDER BY 1;
```

### 3. Geographic Expansion Strategy (Top 5 Markets)
Ranks international trading zones by pure revenue generation to isolate the platform's core target demographics.
```sql
SELECT country, ROUND(SUM(Quantity * UnitPrice), 2) AS revenue
FROM ecommerce_online_data 
WHERE Quantity > 0
GROUP BY country 
ORDER BY revenue DESC LIMIT 5;
```

### 4. Advanced Behavioral Segmentation (Loyalty Archetypes)
Categorizes discrete consumer accounts based on transactional frequency to group profiles into distinct operational engagement segments.
```sql
WITH customer_orders AS (
    SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS total_orders, SUM(Quantity * UnitPrice) AS total_spend
    FROM ecommerce_online_data WHERE CustomerID != '99999' AND Quantity > 0 GROUP BY CustomerID
)
SELECT 
    CASE 
        WHEN total_orders = 1 THEN 'One-Time Buyer'
        WHEN total_orders BETWEEN 2 AND 5 THEN 'Repeat Customer'
        ELSE 'Loyal Power User'
    END AS customer_segment,
    COUNT(*) AS customer_count
FROM customer_orders GROUP BY 1;
```

### 5. Multi-Month Customer Cohort Retention Heatmap Matrix
Maps longitudinal customer lifecycle return loops by calculating active retention windows relative to each user's initial purchase cohort month.
```sql
WITH customer_first_purchase AS (
    SELECT CustomerID, DATE_TRUNC('month', MIN(InvoiceDate)) AS cohort_month
    FROM ecommerce_online_data WHERE CustomerID != '99999' AND Quantity > 0 GROUP BY CustomerID
),
order_months AS (
    SELECT DISTINCT CustomerID, DATE_TRUNC('month', InvoiceDate) AS visit_month
    FROM ecommerce_online_data WHERE CustomerID != '99999' AND Quantity > 0
),
cohort_retention AS (
    SELECT 
        c.cohort_month::DATE as cohort_month,
        (EXTRACT(YEAR FROM o.visit_month) - EXTRACT(YEAR FROM c.cohort_month)) * 12 +
        (EXTRACT(MONTH FROM o.visit_month) - EXTRACT(MONTH FROM c.cohort_month)) AS period_number
    FROM order_months o
    JOIN customer_first_purchase c ON o.CustomerID = c.CustomerID
)
SELECT 
    cohort_month,
    COUNT(CASE WHEN period_number = 0 THEN 1 END) AS month_0,
    COUNT(CASE WHEN period_number = 1 THEN 1 END) AS month_1,
    COUNT(CASE WHEN period_number = 2 THEN 1 END) AS month_2,
    COUNT(CASE WHEN period_number = 3 THEN 1 END) AS month_3
FROM cohort_retention GROUP BY cohort_month ORDER BY cohort_month;
```

### 6. Dynamic Text-Mining & Catalog Classification Rule-Engine
Uses case-insensitive pattern matching to structurally organize unclassified inventory names into structured consumer departments for share-of-wallet analysis.
```sql
SELECT 
    CASE 
        WHEN Description ILIKE '%MUG%' OR Description ILIKE '%TEA%' OR Description ILIKE '%PLATE%' THEN 'Kitchen & Dining'
        WHEN Description ILIKE '%CLOCK%' OR Description ILIKE '%CUSHION%' OR Description ILIKE '%CANDLE%' THEN 'Home Decor'
        WHEN Description ILIKE '%BAG%' OR Description ILIKE '%WALLET%' OR Description ILIKE '%CHARM%' THEN 'Bags & Accessories'
        WHEN Description ILIKE '%CHRISTMAS%' OR Description ILIKE '%PARTY%' OR Description ILIKE '%BUNTING%' THEN 'Party & Seasonal'
        ELSE 'Gifts & Novelties'
    END AS engineered_category,
    ROUND(SUM(Quantity * UnitPrice), 2) AS total_revenue
FROM ecommerce_online_data
WHERE Quantity > 0
GROUP BY 1 ORDER BY total_revenue DESC;
```

---

## 🛠️ Technology Stack & Environment Blueprint
*   **PostgreSQL** — Relational storage schema design, transaction logic filtering, time-series truncations, and window frame calculations.
*   **Python 3.x** — Core data engineering orchestrator using the `psycopg2` driver to handle database operations.
*   **Pandas & NumPy** — Structured array formatting and index adjustments mapping raw metrics into tabular matrices.
*   **Matplotlib & Seaborn** — Visualization layer executing programmatic canvas layouts (including dual-axis timelines, heatmaps, and donut charts).
*   **python-dotenv** — Security implementation isolating production database port configurations from application source code.

```text
├── business_queries_output/    # Automated PNG reporting and plot asset folder
├── pipeline_analytics.py       # Main Python orchestration pipeline execution script
├── queries_manifest.sql        # Standard standalone SQL manifest file
├── .env.template               # Configuration template file for target environment mapping
└── README.md                   # Detailed project documentation
```

To run this system, initialize a functioning PostgreSQL server instance matching the layout of the `ecommerce_online_data` table. Duplicate the `.env.template` asset file to form a production configuration file named `.env` in the root project folder, inserting your local database credentials:
```env
DB_HOST=localhost
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password
DB_PORT=5432
```
Configure your workspace dependencies using local console packaging utilities via `pip install psycopg2 pandas numpy matplotlib seaborn python-dotenv`. Finally, trigger the automation runner file to safely query the database, structure the metrics data frames, and export polished analytics graphics inside the outputs repository directory via `python pipeline_analytics.py`.
