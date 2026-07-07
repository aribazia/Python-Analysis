-- =========================================================================
-- ANALYSIS: FINANCIAL KPI SUMMARY CHART
-- =========================================================================

    SELECT
        ROUND(SUM(Quantity * UnitPrice), 2) AS total_sales,
        SUM(Quantity) AS total_units_sold,
        ROUND(SUM(Quantity * UnitPrice * 0.40), 2) AS estimated_total_profit
    FROM ecommerce_online_data
    WHERE Quantity > 0
      AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE');

-- =========================================================================
-- BUSINESS QUERY 1: TIME-SERIES TIMELINE CHART
--=========================================================================

    SELECT 
        DATE_TRUNC('month', InvoiceDate)::DATE AS sales_month,
        SUM(CASE WHEN Quantity > 0 THEN Quantity * UnitPrice ELSE 0 END) AS pure_sales,
        ABS(SUM(CASE WHEN Quantity < 0 THEN Quantity * UnitPrice ELSE 0 END)) AS total_refunds
    FROM ecommerce_online_data
    WHERE StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY 1 ORDER BY 1;

-- =========================================================================
-- BUSINESS QUERY 2: TOP COUNTRY REVENUE PERFORMANCE CHART
-- =========================================================================

    SELECT country, ROUND(SUM(Quantity * UnitPrice), 2) AS revenue
    FROM ecommerce_online_data 
    WHERE Quantity > 0
    GROUP BY country 
    ORDER BY revenue DESC LIMIT 5;

-- =========================================================================
--  BUSINESS QUERY 3: TOP BEST SELLING PRODUCTS CHART
--=========================================================================

    SELECT Description AS product_name, ROUND(SUM(Quantity * UnitPrice), 2) AS revenue
    FROM ecommerce_online_data
    WHERE Quantity > 0 
      AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY Description 
    ORDER BY revenue DESC LIMIT 10;

-- =========================================================================
-- BUSINESS QUERY 4: TOP CUSTOMERS VALUE CHART
-- =========================================================================

    SELECT customerid, ROUND(SUM(Quantity * UnitPrice), 2) AS customer_value
    FROM ecommerce_online_data
    WHERE customerid != '99999' AND Quantity > 0
    GROUP BY customerid 
    ORDER BY customer_value DESC LIMIT 10;

-- =========================================================================
-- BUSINESS QUERY 5: CUSTOMER LOYALTY ARCHETYPES CHART
--=========================================================================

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
  
--=========================================================================
-- BUSINESS QUERY 6: COHORT ANALYSIS RETENTION HEATMAP
--=========================================================================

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

-- =========================================================================
-- BUSINESS QUERY 7: OPERATIONAL TRAFFIC HEATMAP CHART
-- =========================================================================

    SELECT 
        TO_CHAR(InvoiceDate, 'FMDay') AS day_name,
        EXTRACT(HOUR FROM InvoiceDate)::INT AS hour_of_day,
        COUNT(DISTINCT InvoiceNo) AS total_orders
    FROM ecommerce_online_data
    WHERE Quantity > 0 AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY 1, hour_of_day, EXTRACT(DOW FROM InvoiceDate)
    ORDER BY EXTRACT(DOW FROM InvoiceDate), hour_of_day;

-- =========================================================================
--BUSINESS QUERY 8: TEXT-MINING PRODUCT MIX MARKET SHARE CHART
-- =========================================================================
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