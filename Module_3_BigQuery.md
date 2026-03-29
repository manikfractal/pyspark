# MODULE 3: Google BigQuery - Data Warehouse & Analytics
**Duration:** 3.5 hours | **Difficulty:** Intermediate

---

## 🎯 Learning Objectives

By the end of this module, you will:
- Understand BigQuery architecture and concepts
- Design efficient table schemas
- Write optimized SQL queries
- Use advanced features (nested data, UDFs, etc.)
- Integrate with BI tools
- Optimize query performance and cost

---

## 📚 Content

### 3.1 BigQuery Architecture & Concepts

#### What is BigQuery?

BigQuery is Google's serverless, fully-managed data warehouse that enables:
- **SQL Analytics** on massive datasets (petabytes)
- **Real-time analysis** with streaming inserts
- **No infrastructure management**
- **Automatic scaling** and high availability
- **Cost-effective** pay-per-query model

#### Architecture Components

```
┌─────────────────────────────────────┐
│      BigQuery Architecture          │
├─────────────────────────────────────┤
│                                     │
│  ┌─────────────────────────────┐   │
│  │   REST API / SDK / Console  │   │
│  └──────────────┬──────────────┘   │
│                 ↓                   │
│  ┌─────────────────────────────┐   │
│  │  Query Execution Engine     │   │
│  │  (Distributed SQL Parser)   │   │
│  └──────────────┬──────────────┘   │
│                 ↓                   │
│  ┌─────────────────────────────┐   │
│  │  Columnar Storage Engine    │   │
│  │  (Dremel Technology)        │   │
│  └──────────────┬──────────────┘   │
│                 ↓                   │
│  ┌─────────────────────────────┐   │
│  │   Google Cloud Storage      │   │
│  │   (Data at Rest)            │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

#### Key Concepts

**Datasets**
- Container for tables
- Project-scoped
- Controls access and billing
- Can set location (multi-region, single-region)

**Tables**
- Standard tables (permanent)
- Snapshots (point-in-time copies)
- Views (logical)
- External tables (data in GCS)
- Temporary tables (session-scoped)

**Projects**
- Top-level container
- Manages billing and resources
- Controls API access

---

### 3.2 Schema Design & Data Types

#### Best Practices

```sql
-- ❌ POOR: Generic column names, mixed types
CREATE TABLE users (
  data STRING,
  info STRING,
  val FLOAT64
);

-- ✅ GOOD: Descriptive names, appropriate types
CREATE TABLE users (
  user_id INT64 NOT NULL,
  email STRING NOT NULL,
  created_timestamp TIMESTAMP NOT NULL,
  age INT64,
  is_active BOOLEAN,
  metadata JSON
);
```

#### Data Types Available

```sql
-- Numeric
INT64, FLOAT64, NUMERIC(38,9), BIGNUMERIC(77,38)

-- String & Bytes
STRING, BYTES

-- Date & Time
DATE, TIME, TIMESTAMP, DATETIME

-- Boolean
BOOLEAN

-- Complex
ARRAY<T>, STRUCT<field1 T1, field2 T2>

-- Semi-structured
JSON

-- Special
GEOGRAPHY (for geospatial)
```

#### Table Design Example

```sql
CREATE TABLE events (
  event_id STRING NOT NULL,
  user_id INT64 NOT NULL,
  event_timestamp TIMESTAMP NOT NULL,
  event_type STRING NOT NULL,
  -- Nested structure
  properties STRUCT<
    page_url STRING,
    referrer STRING,
    device STRUCT<
      type STRING,
      os STRING,
      browser STRING
    >
  >,
  -- Array of values
  tags ARRAY<STRING>,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(event_timestamp)
CLUSTER BY user_id, event_type;
```

---

### 3.3 Advanced SQL Queries

#### Working with Nested Data

```sql
-- Access nested fields
SELECT
  event_id,
  properties.page_url,
  properties.device.type,
  properties.device.os
FROM events
WHERE event_timestamp >= TIMESTAMP('2024-01-01');

-- Unnest arrays
SELECT
  event_id,
  user_id,
  tag
FROM events,
UNNEST(tags) AS tag
WHERE DATE(event_timestamp) = '2024-01-15';

-- Aggregate nested data
SELECT
  user_id,
  COUNT(*) as event_count,
  ARRAY_AGG(DISTINCT event_type) as event_types
FROM events
GROUP BY user_id;
```

#### Window Functions

```sql
-- Ranking and numbering
SELECT
  user_id,
  order_amount,
  ROW_NUMBER() OVER (
    PARTITION BY user_id
    ORDER BY order_date DESC
  ) as order_rank,
  SUM(order_amount) OVER (
    PARTITION BY user_id
    ORDER BY order_date
    ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
  ) as rolling_30day_total
FROM orders
ORDER BY user_id, order_rank;
```

#### User-Defined Functions (UDFs)

```sql
-- SQL UDF
CREATE TEMP FUNCTION calculate_discount(price FLOAT64, discount_pct INT64)
RETURNS FLOAT64 AS (
  price * (1 - discount_pct / 100)
);

SELECT
  product_id,
  original_price,
  calculate_discount(original_price, 20) as discounted_price
FROM products;

-- JavaScript UDF (for complex logic)
CREATE TEMP FUNCTION regex_extract_all(text STRING, pattern STRING)
RETURNS ARRAY<STRING>
LANGUAGE js AS """
  let matches = text.match(new RegExp(pattern, 'g'));
  return matches || [];
""";

SELECT
  regex_extract_all(
    'Email: test@example.com, Contact: john@test.com',
    r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
  ) as emails;
```

---

### 3.4 Partitioning & Clustering

#### Partitioning

```sql
-- Partition by date (most common)
CREATE TABLE sales (
  sale_id STRING NOT NULL,
  customer_id INT64 NOT NULL,
  sale_date DATE NOT NULL,
  amount FLOAT64,
  PARTITION BY sale_date
);

-- Partition by timestamp
CREATE TABLE events (
  event_id STRING NOT NULL,
  event_timestamp TIMESTAMP NOT NULL,
  data JSON
)
PARTITION BY TIMESTAMP_TRUNC(event_timestamp, DAY);

-- Partition by range
CREATE TABLE transactions (
  transaction_id STRING NOT NULL,
  amount INT64,
  PARTITION BY RANGE_BUCKET(amount, GENERATE_ARRAY(0, 10000, 1000))
);
```

#### Clustering

```sql
-- Cluster by frequently filtered columns
CREATE TABLE customer_orders (
  order_id STRING NOT NULL,
  customer_id INT64 NOT NULL,
  region STRING NOT NULL,
  order_date DATE NOT NULL,
  amount FLOAT64,
  PARTITION BY order_date
  CLUSTER BY customer_id, region
);

-- This query will be MUCH faster
SELECT
  customer_id,
  SUM(amount) as total
FROM customer_orders
WHERE customer_id = 12345 AND region = 'US'
GROUP BY customer_id;
```

**When to use:**
- **Partitioning:** Large tables, frequent date-based queries
- **Clustering:** Queries filter by specific column values
- **Both:** Large tables with specific access patterns

---

### 3.5 Optimization Techniques

#### Cost Optimization

```sql
-- ❌ EXPENSIVE: Scans entire table
SELECT * FROM large_table;  -- Scans all columns

-- ✅ COST-EFFECTIVE: Select specific columns
SELECT id, name, email FROM large_table;  -- Only needed columns

-- ✅ USE PARTITIONS: Filter by partition key
SELECT * FROM events
WHERE DATE(event_timestamp) = '2024-01-15';  -- Scans only 1 day

-- ✅ APPROXIMATE QUERIES: When exact values aren't needed
SELECT APPROX_COUNT_DISTINCT(user_id) FROM events;  -- Faster, cheaper

-- ✅ SET MAX BYTES BILLED: Prevent runaway costs
SET @@query_max_bytes_billed = 1000000000;  -- 1 GB limit
```

#### Performance Optimization

```sql
-- Use appropriate join order
SELECT
  e.event_id,
  u.user_name,
  e.event_type
FROM large_events e
JOIN small_users u ON e.user_id = u.user_id
WHERE e.event_timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY);

-- Pre-aggregate when possible
SELECT
  DATE(event_timestamp) as event_date,
  event_type,
  COUNT(*) as count
FROM events
GROUP BY event_date, event_type;

-- Use EXCEPT for negative conditions sparingly
SELECT * FROM orders
WHERE order_status NOT IN ('cancelled', 'returned');  -- Fast
```

---

### 3.6 BI Integration

#### Looker Integration

```sql
-- Create a view for Looker
CREATE VIEW user_analytics AS
SELECT
  u.user_id,
  u.user_name,
  u.signup_date,
  COUNT(DISTINCT o.order_id) as order_count,
  SUM(o.order_amount) as total_revenue,
  MAX(o.order_date) as last_order_date
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
GROUP BY u.user_id, u.user_name, u.signup_date;
```

#### Data Studio Integration

```sql
-- Create metric views for dashboards
CREATE VIEW daily_metrics AS
SELECT
  DATE(event_timestamp) as metric_date,
  event_type,
  COUNT(*) as events,
  COUNT(DISTINCT user_id) as unique_users,
  CURRENT_TIMESTAMP() as last_updated
FROM events
WHERE event_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
GROUP BY metric_date, event_type;
```

---

### 3.7 Hands-on Lab: Complex Queries & Optimization

#### Dataset Setup

```sql
-- Create sample tables
CREATE TABLE IF NOT EXISTS training_dataset.customers (
  customer_id INT64,
  customer_name STRING,
  email STRING,
  country STRING,
  signup_date DATE
);

CREATE TABLE IF NOT EXISTS training_dataset.orders (
  order_id INT64,
  customer_id INT64,
  order_date DATE,
  order_amount FLOAT64,
  status STRING
) PARTITION BY order_date;

-- Insert sample data
INSERT INTO training_dataset.customers VALUES
  (1, 'Alice Johnson', 'alice@example.com', 'USA', '2023-01-15'),
  (2, 'Bob Smith', 'bob@example.com', 'UK', '2023-02-20'),
  (3, 'Charlie Brown', 'charlie@example.com', 'USA', '2023-03-10');

INSERT INTO training_dataset.orders VALUES
  (101, 1, '2024-01-05', 150.00, 'completed'),
  (102, 1, '2024-01-12', 200.00, 'completed'),
  (103, 2, '2024-01-08', 75.50, 'completed'),
  (104, 3, '2024-01-15', 500.00, 'pending');
```

#### Exercise 1: Basic Aggregation

```sql
-- Find total revenue by country
SELECT
  c.country,
  COUNT(DISTINCT c.customer_id) as num_customers,
  COUNT(o.order_id) as num_orders,
  SUM(o.order_amount) as total_revenue
FROM training_dataset.customers c
LEFT JOIN training_dataset.orders o ON c.customer_id = o.customer_id
GROUP BY c.country
ORDER BY total_revenue DESC;
```

#### Exercise 2: Window Functions

```sql
-- Customer order history with running totals
SELECT
  c.customer_name,
  o.order_id,
  o.order_date,
  o.order_amount,
  ROW_NUMBER() OVER (
    PARTITION BY o.customer_id
    ORDER BY o.order_date
  ) as order_sequence,
  SUM(o.order_amount) OVER (
    PARTITION BY o.customer_id
    ORDER BY o.order_date
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) as cumulative_spending
FROM training_dataset.customers c
JOIN training_dataset.orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_name, o.order_date;
```

#### Exercise 3: UDF Application

```sql
-- Create revenue tier UDF
CREATE TEMP FUNCTION get_revenue_tier(total_revenue FLOAT64)
RETURNS STRING AS (
  CASE
    WHEN total_revenue >= 500 THEN 'Platinum'
    WHEN total_revenue >= 250 THEN 'Gold'
    WHEN total_revenue >= 100 THEN 'Silver'
    ELSE 'Bronze'
  END
);

-- Apply UDF
SELECT
  c.customer_name,
  SUM(o.order_amount) as total_revenue,
  get_revenue_tier(SUM(o.order_amount)) as tier
FROM training_dataset.customers c
LEFT JOIN training_dataset.orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_name
ORDER BY total_revenue DESC;
```

---

## 📊 Performance Comparison

```
Operation              Without Partition  With Partition  Improvement
──────────────────────────────────────────────────────────────────
Scan 1 year daily data    1 TB scanned     1 day (100 GB)   10x faster
Bytes billed              $6.25             $0.63            10x cheaper
Query time                45 seconds        2 seconds        22x faster
```

---

## ❓ Quiz

1. What does BigQuery charge for?
   - **A) TB of data scanned** ✅
   - B) GB of data stored
   - C) Hours of query execution
   - D) Number of tables

2. Which is better for frequent filtering?
   - A) Partitioning only
   - **B) Both Partitioning and Clustering** ✅
   - C) Clustering only
   - D) Neither

3. How do you access nested STRUCT fields?
   - A) STRUCT.field
   - **B) properties.field** ✅
   - C) properties['field']
   - D) Both B and C

4. What's the benefit of UDFs?
   - A) Reusable logic
   - B) Complex transformations
   - C) Better readability
   - **D) All of the above** ✅

---

## 📝 Troubleshooting

| Issue | Solution |
|-------|----------|
| Query too expensive | Add column filtering, use partitions |
| Slow query | Check execution plan, add clustering |
| JOIN timeout | Use approximate joins, break into steps |
| Memory error | Reduce data volume, use materialized views |

---

## 📚 Additional Resources

- [BigQuery Best Practices](https://cloud.google.com/bigquery/docs/best-practices)
- [BigQuery SQL Reference](https://cloud.google.com/bigquery/docs/reference/standard-sql)
- [Query Pricing Calculator](https://cloud.google.com/bigquery/pricing)

---

## ✅ Summary

- BigQuery is a serverless data warehouse
- Design schemas with appropriate data types
- Use partitioning and clustering for performance
- Optimize queries to reduce costs
- Integrate with BI tools for visualization

**Next Module:** Dataflow & Stream Processing
