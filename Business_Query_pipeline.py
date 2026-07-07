import os
import psycopg2
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv

# Initialize global layout configurations
load_dotenv()
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.ion()  # Enables smooth interactive window management in VS Code

# Automatically handle directory management safely
os.makedirs("business_queries_output", exist_ok=True)

print("====================================================================")
print("  STARTING FULL PORTFOLIO PIPELINE: EVERY QUERY VISUALIZED       ")
print("====================================================================")

def get_db_connection():
    """Secure database connection manager pulling credentials from local env file."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT")
    )

# =========================================================================
# ANALYSIS: FINANCIAL KPI SUMMARY CHART
# =========================================================================
def plot_financial_kpis():
    print("\n Generating Financial Summary KPI Chart...")
    conn = get_db_connection()
    
    query = """
    SELECT
        ROUND(SUM(Quantity * UnitPrice), 2) AS total_sales,
        SUM(Quantity) AS total_units_sold,
        ROUND(SUM(Quantity * UnitPrice * 0.40), 2) AS estimated_total_profit
    FROM ecommerce_online_data
    WHERE Quantity > 0
      AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE');
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Restructure data specifically for a clear comparative bar chart
    metrics = ['Gross Revenue ($)', 'Estimated Profit ($)']
    values = [df['total_sales'].iloc[0], df['estimated_total_profit'].iloc[0]]
    
    plt.figure(figsize=(7, 5))
    bars = plt.bar(metrics, values, color=['#2b5c8f', '#b5cf69'], width=0.5)
    
    # Dynamically inject value numbers right on top of the bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + (height*0.01),
                 f"${height:,.2f}", ha='center', va='bottom', fontweight='bold')
                 
    plt.title('High-Level Financial Performance Overview', fontsize=12, fontweight='bold', pad=12)
    plt.ylabel('Financial Value Scale')
    plt.tight_layout()
    plt.savefig('business_queries_output/01_financial_kpi_summary.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 1: TIME-SERIES TIMELINE CHART
# =========================================================================
def plot_monthly_trends():
    print("\n Generating Monthly Sales Timeline Trend Chart...")
    conn = get_db_connection()
    
    query = """
    SELECT 
        DATE_TRUNC('month', InvoiceDate)::DATE AS sales_month,
        SUM(CASE WHEN Quantity > 0 THEN Quantity * UnitPrice ELSE 0 END) AS pure_sales,
        ABS(SUM(CASE WHEN Quantity < 0 THEN Quantity * UnitPrice ELSE 0 END)) AS total_refunds
    FROM ecommerce_online_data
    WHERE StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY 1 ORDER BY 1;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    df['sales_month'] = pd.to_datetime(df['sales_month'])
    
    plt.figure(figsize=(12, 5))
    plt.plot(df['sales_month'], df['pure_sales'], label='Gross Purchases', color='#1a5f7a', linewidth=2.5, marker='o')
    plt.fill_between(df['sales_month'], df['pure_sales'], color='#1a5f7a', alpha=0.15)
    plt.bar(df['sales_month'], df['total_refunds'], width=15, label='Total Refunds (Absolute Value)', color='#ae445a', alpha=0.8)
    
    plt.title('Monthly Sales Performance Timeline vs. Product Returns Volume', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Calendar Timeline')
    plt.ylabel('Financial Value ($)')
    plt.xticks(df['sales_month'], df['sales_month'].dt.strftime('%b %Y'), rotation=45)
    plt.legend(loc='upper left', frameon=True)
    plt.tight_layout()
    
    plt.savefig('business_queries_output/02_monthly_sales_trends.png', dpi=300)
    plt.show(block=True)  

# =========================================================================
# BUSINESS QUERY 2: TOP COUNTRY REVENUE PERFORMANCE CHART
# =========================================================================
def plot_country_performance():
    print("\n Generating Country Revenue Breakdown Chart...")
    conn = get_db_connection()
    
    query = """
    SELECT country, ROUND(SUM(Quantity * UnitPrice), 2) AS revenue
    FROM ecommerce_online_data 
    WHERE Quantity > 0
    GROUP BY country 
    ORDER BY revenue DESC LIMIT 5;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    plt.figure(figsize=(9, 5))
    # Horizontal bar plot shows categorical lengths clearly for presentation
    sns.barplot(x='revenue', y='country', data=df, palette='Blues_r')
    plt.title('Top 5 Global Markets by Extracted Gross Revenue', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Total Financial Revenue ($)')
    plt.ylabel('Country Demographics')
    plt.tight_layout()
    plt.savefig('business_queries_output/03_geographic_sales.png', dpi=300)
    plt.show(block=True)

# =========================================================================
#  BUSINESS QUERY 3: TOP BEST SELLING PRODUCTS CHART
# =========================================================================
def plot_top_products():
    print("\n🏆 Generating Best-Selling Product Performance Chart...")
    conn = get_db_connection()
    
    query = """
    SELECT Description AS product_name, ROUND(SUM(Quantity * UnitPrice), 2) AS revenue
    FROM ecommerce_online_data
    WHERE Quantity > 0 
      AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY Description 
    ORDER BY revenue DESC LIMIT 10;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x='revenue', y='product_name', data=df, palette='viridis')
    plt.title('Top 10 High-Velocity Products Ranked by Generated Revenue', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Total Revenue Accrued ($)')
    plt.ylabel('Product Description')
    plt.tight_layout()
    plt.savefig('business_queries_output/04_top_products_ranking.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 4: TOP CUSTOMERS VALUE CHART
# =========================================================================
def plot_customer_clv():
    print("\n Generating Top High-Value Customer Value Chart...")
    conn = get_db_connection()
    
    query = """
    SELECT customerid, ROUND(SUM(Quantity * UnitPrice), 2) AS customer_value
    FROM ecommerce_online_data
    WHERE customerid != '99999' AND Quantity > 0
    GROUP BY customerid 
    ORDER BY customer_value DESC LIMIT 10;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Ensure IDs behave cleanly as standard categorical strings on the axes
    df['customerid'] = "User #" + df['customerid'].astype(str)
    
    plt.figure(figsize=(9, 5))
    sns.barplot(x='customerid', y='customer_value', data=df, color='#4682b4')
    plt.title('Top 10 Enterprise Customer Profiles mapped by Lifetime Value (CLV)', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Anonymized Customer Identifiers')
    plt.ylabel('Cumulative Lifetime Spend ($)')
    plt.xticks(rotation=35)
    plt.tight_layout()
    plt.savefig('business_queries_output/05_customer_lifetime_value.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 5: CUSTOMER LOYALTY ARCHETYPES CHART
# =========================================================================
def plot_loyalty_segments():
    print("\n Generating Customer Archetype Segments Chart...")
    conn = get_db_connection()
    
    query = """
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
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    plt.figure(figsize=(6, 6))
    plt.pie(df['customer_count'], labels=df['customer_segment'], autopct='%1.1f%%', startangle=140, 
            colors=['#e7ba52', '#6baed6', '#2b5c8f'], wedgeprops=dict(width=0.4, edgecolor='w'))
    plt.title('Market Share Contribution of Customer Retention Segments', fontsize=12, fontweight='bold', pad=12)
    plt.tight_layout()
    plt.savefig('business_queries_output/06_customer_loyalty_segments.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 6: COHORT ANALYSIS RETENTION HEATMAP
# =========================================================================
def plot_cohort_retention():
    print("\n Generating Cohort Analysis Retention Map...")
    conn = get_db_connection()
    
    query = """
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
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # Process values into dynamic percentage structures based on starting sizes (month 0)
    df = df.set_index('cohort_month')
    retention_pct = df.div(df['month_0'], axis=0) * 100
    
    plt.figure(figsize=(10, 5))
    sns.heatmap(retention_pct[['month_0', 'month_1', 'month_2', 'month_3']], annot=True, fmt='.1f', cmap='Purples', cbar_kws={'label': 'Retention Rate (%)'})
    plt.title('Customer Retention Dynamic Lifespan (Monthly Cohorts Analysis)', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Subsequent Lifecycle Tracking Thresholds')
    plt.ylabel('Cohort Inception Windows')
    plt.tight_layout()
    plt.savefig('business_queries_output/07_cohort_analysis_heatmap.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 7: OPERATIONAL TRAFFIC HEATMAP CHART
# =========================================================================
def plot_operational_heatmap():
    print("\n Generating Day vs Hour Checkout Concentration Heatmap...")
    conn = get_db_connection()
    
    query = """
    SELECT 
        TO_CHAR(InvoiceDate, 'FMDay') AS day_name,
        EXTRACT(HOUR FROM InvoiceDate)::INT AS hour_of_day,
        COUNT(DISTINCT InvoiceNo) AS total_orders
    FROM ecommerce_online_data
    WHERE Quantity > 0 AND StockCode NOT IN ('POST', 'D', 'DOT', 'M', 'BANK CHARGES', 'AMAZONFEE')
    GROUP BY 1, hour_of_day, EXTRACT(DOW FROM InvoiceDate)
    ORDER BY EXTRACT(DOW FROM InvoiceDate), hour_of_day;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    heatmap_data = df.pivot(index='day_name', columns='hour_of_day', values='total_orders').fillna(0)
    day_order = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    heatmap_data = heatmap_data.reindex(day_order)
    
    plt.figure(figsize=(11, 4))
    sns.heatmap(heatmap_data, cmap='YlGnBu', cbar_kws={'label': 'Total Checkout Invoices'}, linewidths=0.5)
    plt.title('Concentration of Operational Checkout Traffic Matrix', fontsize=12, fontweight='bold', pad=12)
    plt.xlabel('Hour of Day (24-Hour Clock)')
    plt.ylabel('Day of Week')
    plt.tight_layout()
    
    plt.savefig('business_queries_output/08_shopping_traffic_heatmap.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# BUSINESS QUERY 8: TEXT-MINING PRODUCT MIX MARKET SHARE CHART
# =========================================================================
def plot_engineered_categories():
    print("\n Processing Text-Mining Rule Engine and Category Market Shares Chart...")
    conn = get_db_connection()
    
    query = """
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
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    plt.figure(figsize=(6, 6))
    colors = ['#2b5c8f', '#4682b4', '#6baed6', '#b5cf69', '#e7ba52']
    
    plt.pie(
        df['total_revenue'], 
        labels=df['engineered_category'], 
        autopct='%1.1f%%', 
        startangle=140, 
        colors=colors, 
        wedgeprops=dict(width=0.4, edgecolor='w', linewidth=1.5)
    )
    plt.title('Revenue Value Mix Matrix by Engineered Product Category', fontsize=12, fontweight='bold', pad=12)
    plt.tight_layout()
    
    plt.savefig('business_queries_output/09_category_market_share.png', dpi=300)
    plt.show(block=True)

# =========================================================================
# SYSTEM RUNTIME EXECUTOR
# =========================================================================
if __name__ == "__main__":
    try:
        # Sequentially trigger every targeted analytics runtime element
        plot_financial_kpis()
        plot_monthly_trends()
        plot_country_performance()
        plot_top_products()
        plot_customer_clv()
        plot_loyalty_segments()
        plot_cohort_retention()
        plot_operational_heatmap()
        plot_engineered_categories()
        
        print("\n====================================================================")
        print("  SUCCESSFUL: Every business query is visualized inside /output_plots/ ")
        print("====================================================================")
        
    except Exception as general_error:
        print("\n CRITICAL PIPELINE FAILURE. Stacktrace breakdown:")
        print(general_error)