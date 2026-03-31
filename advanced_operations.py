"""
Advanced PySpark Operations with Customer and Sales Data
Demonstrates window functions, filtering, and transformations
"""

from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    sum, avg, count, col, rank, dense_rank,
    row_number, when, year, month, datediff, current_date
)
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType, DateType

spark = SparkSession.builder \
    .appName("AdvancedCustomerSalesAnalysis") \
    .getOrCreate()

# ============================================
# Sample Data
# ============================================
customer_schema = StructType([
    StructField("customer_id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("signup_date", DateType(), True)
])

customer_data = [
    (1, "John Doe", "john@example.com", "2023-01-15"),
    (2, "Jane Smith", "jane@example.com", "2023-02-20"),
    (3, "Bob Johnson", "bob@example.com", "2023-03-10"),
    (4, "Alice Brown", "alice@example.com", "2023-04-05"),
    (5, "Charlie Wilson", "charlie@example.com", "2023-05-12"),
]

customers_df = spark.createDataFrame(customer_data, schema=customer_schema)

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
# Window Functions
# ============================================

# Join data
customer_sales = customers_df.join(
    sales_df,
    customers_df.customer_id == sales_df.customer_id,
    "inner"
)

# Window partitioned by customer
window_spec = Window.partitionBy("customer_id").orderBy(col("sale_date").desc())

print("=== CUSTOMER PURCHASE RANKING ===")
ranked_sales = customer_sales.withColumn(
    "purchase_rank", rank().over(window_spec)
).withColumn(
    "purchase_sequence", row_number().over(window_spec)
).select("name", "product", "amount", "sale_date", "purchase_rank", "purchase_sequence")
ranked_sales.show()

# Running total by customer
window_running = Window.partitionBy("customer_id").orderBy("sale_date")

print("\n=== RUNNING TOTAL PER CUSTOMER ===")
running_total = customer_sales.withColumn(
    "running_total", sum("amount").over(window_running)
).select("name", "product", "amount", "sale_date", "running_total")
running_total.show()

# ============================================
# Filtering and Conditional Logic
# ============================================

print("\n=== HIGH VALUE CUSTOMERS (Total > $200) ===")
high_value = customer_sales.groupBy("customer_id", "name").agg(
    sum("amount").alias("total_spent")
).filter(col("total_spent") > 200)
high_value.show()

print("\n=== SALES WITH CATEGORY ===")
sales_with_category = customer_sales.withColumn(
    "sales_category",
    when(col("amount") < 100, "Low")
    .when(col("amount") < 200, "Medium")
    .otherwise("High")
).select("name", "product", "amount", "sales_category")
sales_with_category.show()

# ============================================
# Customer Segmentation
# ============================================

print("\n=== CUSTOMER SEGMENTS ===")
customer_summary = customer_sales.groupBy("customer_id", "name").agg(
    count("sale_id").alias("purchase_count"),
    sum("amount").alias("lifetime_value"),
    avg("amount").alias("avg_order_value")
).withColumn(
    "segment",
    when(col("lifetime_value") >= 300, "VIP")
    .when(col("lifetime_value") >= 150, "Regular")
    .otherwise("New")
).orderBy(col("lifetime_value").desc())
customer_summary.show()

# ============================================
# Data Quality Checks
# ============================================

print("\n=== DATA QUALITY CHECKS ===")
print(f"Total customers: {customers_df.count()}")
print(f"Total sales: {sales_df.count()}")
print(f"Customers with sales: {customer_sales.select('customer_id').distinct().count()}")
print(f"Total revenue: ${customer_sales.agg(sum('amount')).collect()[0][0]:.2f}")

spark.stop()
