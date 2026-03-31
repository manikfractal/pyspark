"""
PySpark Customer and Sales Analysis
Demonstrates common operations with customer and sales tables
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import sum, avg, count, col, year, month
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType, DateType

# Create Spark Session
spark = SparkSession.builder \
    .appName("CustomerSalesAnalysis") \
    .getOrCreate()

# ============================================
# Create Sample Customer Table
# ============================================
customer_schema = StructType([
    StructField("customer_id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("city", StringType(), True),
    StructField("country", StringType(), True)
])

customer_data = [
    (1, "John Doe", "john@example.com", "New York", "USA"),
    (2, "Jane Smith", "jane@example.com", "London", "UK"),
    (3, "Bob Johnson", "bob@example.com", "Toronto", "Canada"),
    (4, "Alice Brown", "alice@example.com", "Sydney", "Australia"),
    (5, "Charlie Wilson", "charlie@example.com", "Mumbai", "India"),
]

customers_df = spark.createDataFrame(customer_data, schema=customer_schema)

# ============================================
# Create Sample Sales Table
# ============================================
sales_schema = StructType([
    StructField("sale_id", IntegerType(), True),
    StructField("customer_id", IntegerType(), True),
    StructField("amount", DoubleType(), True),
    StructField("sale_date", DateType(), True),
    StructField("product", StringType(), True)
])

sales_data = [
    (101, 1, 100.0, "2024-01-15", "Laptop"),
    (102, 1, 50.0, "2024-02-20", "Mouse"),
    (103, 2, 200.0, "2024-01-25", "Keyboard"),
    (104, 3, 150.0, "2024-03-10", "Monitor"),
    (105, 1, 75.0, "2024-03-15", "USB Cable"),
    (106, 4, 300.0, "2024-02-05", "Tablet"),
    (107, 2, 120.0, "2024-03-20", "Headphones"),
    (108, 5, 250.0, "2024-02-28", "Printer"),
    (109, 3, 80.0, "2024-03-25", "Monitor Stand"),
    (110, 4, 90.0, "2024-01-30", "Webcam"),
]

sales_df = spark.createDataFrame(sales_data, schema=sales_schema)

# ============================================
# Display Tables
# ============================================
print("=== CUSTOMER TABLE ===")
customers_df.show()

print("\n=== SALES TABLE ===")
sales_df.show()

# ============================================
# Analysis Examples
# ============================================

# 1. Join customer and sales data
print("\n=== CUSTOMER SALES JOIN ===")
customer_sales = customers_df.join(
    sales_df,
    customers_df.customer_id == sales_df.customer_id,
    "inner"
)
customer_sales.show()

# 2. Total sales per customer
print("\n=== TOTAL SALES PER CUSTOMER ===")
sales_per_customer = customer_sales.groupBy(
    customers_df.customer_id,
    customers_df.name
).agg(
    sum("amount").alias("total_sales"),
    count("sale_id").alias("num_purchases")
).orderBy(col("total_sales").desc())
sales_per_customer.show()

# 3. Average purchase amount by customer
print("\n=== AVERAGE PURCHASE AMOUNT ===")
avg_purchase = customer_sales.groupBy(
    customers_df.name
).agg(
    avg("amount").alias("avg_purchase_amount")
).orderBy(col("avg_purchase_amount").desc())
avg_purchase.show()

# 4. Total sales by country
print("\n=== SALES BY COUNTRY ===")
sales_by_country = customer_sales.groupBy(
    customers_df.country
).agg(
    sum("amount").alias("total_sales")
).orderBy(col("total_sales").desc())
sales_by_country.show()

# 5. Monthly sales trend
print("\n=== MONTHLY SALES TREND ===")
monthly_sales = sales_df.withColumn(
    "month", month("sale_date")
).groupBy("month").agg(
    sum("amount").alias("monthly_total"),
    count("sale_id").alias("num_sales")
).orderBy("month")
monthly_sales.show()

# Stop the session
spark.stop()
