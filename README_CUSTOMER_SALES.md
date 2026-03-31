# PySpark Customer & Sales Analysis

This project demonstrates common PySpark operations with customer and sales data.

## Files

### 1. `customer_sales_analysis.py`
Basic examples with sample data:
- Creating customer and sales tables
- Joining tables
- Aggregations (total sales, averages)
- Grouping by country
- Monthly sales trends

**Run:**
```bash
spark-submit customer_sales_analysis.py
```

### 2. `advanced_operations.py`
Advanced PySpark features:
- Window functions (ranking, running totals)
- Conditional logic (CASE WHEN)
- Customer segmentation
- Data quality checks
- Purchase ranking per customer

**Run:**
```bash
spark-submit advanced_operations.py
```

## Table Schemas

### Customer Table
- `customer_id` (int): Unique customer identifier
- `name` (string): Customer name
- `email` (string): Customer email
- `city` (string): Customer city
- `country` (string): Customer country
- `signup_date` (date): Date customer signed up

### Sales Table
- `sale_id` (int): Unique sale identifier
- `customer_id` (int): Foreign key to customer
- `amount` (double): Sale amount
- `sale_date` (date): Date of sale
- `product` (string): Product name

## Common Operations

### Join Customer and Sales
```python
customer_sales = customers_df.join(
    sales_df,
    customers_df.customer_id == sales_df.customer_id,
    "inner"
)
```

### Total Sales Per Customer
```python
sales_per_customer = customer_sales.groupBy(
    "customer_id", "name"
).agg(
    sum("amount").alias("total_sales")
).orderBy(col("total_sales").desc())
```

### Window Functions
```python
window_spec = Window.partitionBy("customer_id").orderBy("sale_date")
ranked_sales = customer_sales.withColumn(
    "rank", rank().over(window_spec)
)
```

## Requirements
- Apache Spark 3.0+
- Python 3.7+
- PySpark

## Installation
```bash
pip install pyspark
```
