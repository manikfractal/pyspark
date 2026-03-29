# GCP L1 Training - Capstone Project
**Real-world end-to-end data solution**

---

## 📋 Project Overview

**Duration:** 2-4 hours
**Difficulty:** Advanced
**Team Size:** Individual or 2-3 person team

### Business Problem

A mid-sized e-commerce company needs a data platform to:
- Analyze customer purchase patterns
- Identify top 10 customers who bought top 5 products in last 3 months
- Create real-time dashboards
- Monitor KPIs
- Optimize marketing spend

---

## 🎯 Project Objectives

By completing this project, you will:

✅ **Integrate multiple GCP services**
- Cloud Storage → Data ingestion
- Dataflow → Data processing
- BigQuery → Data warehousing
- Pub/Sub → Real-time events
- Looker → Visualization

✅ **Build production-like pipeline**
- Error handling
- Data validation
- Monitoring
- Documentation

✅ **Create business insights**
- Customer segmentation
- Product analysis
- Trend identification
- Revenue optimization

---

## 📊 Solution Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                          │
│  • CSV files (Customers, Products, Orders, Sales)           │
│  • Real-time events (Pub/Sub)                               │
└──────────────────┬───────────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────────────────────────────┐
│                   INGESTION LAYER                            │
│  • Cloud Storage (Raw Zone - Bronze)                        │
│  • Pub/Sub (Event streaming)                                │
└──────────────────┬───────────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────────────────────────────┐
│                   PROCESSING LAYER                           │
│  • Dataflow (Batch & Stream)                                │
│  • Data validation & cleansing                              │
└──────────────────┬───────────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────────────────────────────┐
│                    STORAGE LAYER                             │
│  • Cloud Storage (Processed Zone - Silver)                  │
│  • BigQuery (Analytics Zone - Gold)                         │
│    - Raw tables                                              │
│    - Cleaned tables                                          │
│    - Analytics views                                         │
└──────────────────┬───────────────────────────────────────────┘
                   ↓
┌──────────────────────────────────────────────────────────────┐
│                 ANALYTICS & BI LAYER                         │
│  • BigQuery views                                            │
│  • Looker dashboards                                         │
│  • Real-time metrics                                         │
└──────────────────────────────────────────────────────────────┘
```

---

## 📋 Requirements

### Functional Requirements

**1. Data Ingestion**
- [ ] Upload customer, product, and sales data from CSV to Cloud Storage
- [ ] Set up Pub/Sub topic for real-time events
- [ ] Create data validation rules
- [ ] Handle data quality issues

**2. Data Processing**
- [ ] Build batch Dataflow pipeline
  - Read from Cloud Storage
  - Validate data
  - Transform (join tables, enrich)
  - Write to BigQuery
- [ ] Build streaming Dataflow pipeline
  - Read from Pub/Sub
  - Window events (hourly)
  - Aggregate metrics
  - Write to BigQuery
- [ ] Implement error handling

**3. Data Analysis**
- [ ] Query: Top 10 customers by spend (last 3 months)
- [ ] Query: Top 5 products by quantity sold (last 3 months)
- [ ] Query: Customers who bought top 5 products
- [ ] Query: Customer segmentation (high/medium/low value)
- [ ] Query: Product cross-purchase patterns

**4. Analytics & Visualization**
- [ ] Create Looker dashboard
- [ ] Show KPIs:
  - Total revenue
  - Customer count
  - Average order value
  - Top products
  - Top customers
- [ ] Add filters (date range, product, customer)
- [ ] Include trend charts

**5. Monitoring & Operations**
- [ ] Set up logging
- [ ] Monitor pipeline health
- [ ] Create alerts
- [ ] Document architecture

### Non-Functional Requirements

- **Performance:** Queries complete in < 10 seconds
- **Reliability:** 99% uptime target
- **Cost:** < $50/month
- **Maintainability:** Code is documented and clean
- **Scalability:** Can handle 10x data growth

---

## 📁 Deliverables

### 1. Architecture Documentation
- [ ] Architecture diagram (Mermaid or Draw.io)
- [ ] Data flow description
- [ ] Technology selection rationale
- [ ] Design decisions document

### 2. Code
- [ ] Dataflow batch pipeline (Python)
- [ ] Dataflow streaming pipeline (Python)
- [ ] BigQuery SQL queries
- [ ] Configuration files
- [ ] README with setup instructions

### 3. Data
- [ ] Sample dataset (CSV files)
- [ ] Data dictionary
- [ ] Schema documentation

### 4. Analytics
- [ ] Looker dashboard exported
- [ ] Query documentation
- [ ] Business insights report

### 5. Presentation
- [ ] 15-minute presentation
- [ ] Live demo
- [ ] Architecture walkthrough
- [ ] Key findings & recommendations

---

## 🔨 Implementation Guide

### Phase 1: Setup (30 minutes)

```bash
# Create project structure
mkdir capstone-project
cd capstone-project

# Create directories
mkdir -p data pipelines sql dashboards docs

# Create sample data
cat > data/customers.csv << 'EOF'
customer_id,name,email,country,signup_date
1,Alice Johnson,alice@example.com,USA,2023-01-15
2,Bob Smith,bob@example.com,UK,2023-02-20
3,Charlie Brown,charlie@example.com,USA,2023-03-10
EOF

# Initialize git
git init
echo "node_modules/" > .gitignore
echo "*.pyc" >> .gitignore
```

### Phase 2: Data Ingestion (45 minutes)

```bash
# Create GCS bucket
BUCKET="gs://capstone-$(date +%s)"
gsutil mb ${BUCKET}

# Upload data
gsutil -m cp data/*.csv ${BUCKET}/raw/

# Create BigQuery datasets
bq mk ecommerce_raw
bq mk ecommerce_processed
bq mk ecommerce_analytics
```

### Phase 3: Processing Pipeline (1 hour)

```python
# pipelines/batch_pipeline.py
import apache_beam as beam
import json
from apache_beam.options.pipeline_options import PipelineOptions

class ValidateOrderFn(beam.DoFn):
    def process(self, element):
        try:
            order = json.loads(element)
            if order.get('order_id') and order.get('customer_id'):
                yield order
        except json.JSONDecodeError:
            pass

def run_pipeline():
    options = PipelineOptions(
        project='your-project',
        runner='DataflowRunner',
        region='us-central1',
        temp_location='gs://your-bucket/temp'
    )

    with beam.Pipeline(options=options) as p:
        (p
         | 'Read' >> beam.io.ReadFromText('gs://bucket/raw/orders.jsonl')
         | 'Validate' >> beam.ParDo(ValidateOrderFn())
         | 'WriteToBQ' >> beam.io.WriteToBigQuery(
             'project:ecommerce_raw.orders',
             schema='order_id:STRING,customer_id:INTEGER,amount:FLOAT64'
         )
        )

if __name__ == '__main__':
    run_pipeline()
```

### Phase 4: Analytics Queries (45 minutes)

```sql
-- Query 1: Top 10 Customers (Last 3 Months)
SELECT
  c.customer_id,
  c.name,
  COUNT(DISTINCT o.order_id) as order_count,
  SUM(o.amount) as total_spent,
  MAX(o.order_date) as last_order_date
FROM ecommerce_raw.customers c
LEFT JOIN ecommerce_raw.orders o
  ON c.customer_id = o.customer_id
  AND o.order_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH)
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC
LIMIT 10;

-- Query 2: Top 5 Products (Last 3 Months)
SELECT
  p.product_id,
  p.name,
  COUNT(DISTINCT ol.order_id) as orders,
  SUM(ol.quantity) as total_quantity,
  SUM(ol.quantity * ol.unit_price) as revenue
FROM ecommerce_raw.products p
LEFT JOIN ecommerce_raw.order_lines ol
  ON p.product_id = ol.product_id
LEFT JOIN ecommerce_raw.orders o
  ON ol.order_id = o.order_id
  AND o.order_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH)
GROUP BY p.product_id, p.name
ORDER BY total_quantity DESC
LIMIT 5;

-- Query 3: Customers Who Bought Top 5 Products
WITH top_products AS (
  SELECT product_id
  FROM (
    SELECT
      p.product_id,
      SUM(ol.quantity) as qty
    FROM ecommerce_raw.products p
    LEFT JOIN ecommerce_raw.order_lines ol ON p.product_id = ol.product_id
    LEFT JOIN ecommerce_raw.orders o ON ol.order_id = o.order_id
    WHERE o.order_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH)
    GROUP BY p.product_id
    ORDER BY qty DESC
    LIMIT 5
  )
)
SELECT DISTINCT
  c.customer_id,
  c.name,
  c.email,
  COUNT(DISTINCT ol.order_id) as order_count,
  SUM(ol.quantity * ol.unit_price) as revenue
FROM ecommerce_raw.customers c
JOIN ecommerce_raw.orders o ON c.customer_id = o.customer_id
JOIN ecommerce_raw.order_lines ol ON o.order_id = ol.order_id
WHERE ol.product_id IN (SELECT product_id FROM top_products)
  AND o.order_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 MONTH)
GROUP BY c.customer_id, c.name, c.email
ORDER BY revenue DESC
LIMIT 10;
```

### Phase 5: Looker Dashboard (45 minutes)

1. Connect Looker to BigQuery
2. Create views for dashboards
3. Build visualizations:
   - KPI cards (Revenue, Customer count, AOV)
   - Top customers chart
   - Top products chart
   - Revenue trend line
   - Customer segmentation pie chart
4. Add interactivity (filters, drill-down)
5. Export dashboard

---

## 📊 Sample Data

Create representative sample data:

```csv
# customers.csv
customer_id,name,email,country,signup_date
1,Alice Johnson,alice@example.com,USA,2023-01-15
2,Bob Smith,bob@example.com,UK,2023-02-20
...

# products.csv
product_id,name,category,unit_price
1,Laptop,Electronics,999.99
2,Mouse,Electronics,29.99
...

# orders.csv
order_id,customer_id,order_date,status
1,1,2024-01-15,completed
2,2,2024-01-16,completed
...

# order_lines.csv
order_line_id,order_id,product_id,quantity,unit_price
1,1,1,1,999.99
2,1,2,2,29.99
...
```

---

## 🧪 Testing Checklist

- [ ] Data loads correctly into BigQuery
- [ ] Dataflow pipeline completes without errors
- [ ] SQL queries return correct results
- [ ] Dashboard visualizations display properly
- [ ] Filters work correctly
- [ ] Performance meets requirements (< 10s queries)
- [ ] Error handling works
- [ ] Documentation is complete

---

## 📈 Success Criteria

**Excellent (90-100%)**
- All requirements completed
- Production-quality code
- Comprehensive documentation
- Insightful analysis
- Professional presentation

**Good (80-89%)**
- All requirements completed
- Clean code with minor issues
- Complete documentation
- Basic analysis
- Clear presentation

**Satisfactory (70-79%)**
- Most requirements completed
- Functional code
- Basic documentation
- Limited analysis
- Adequate presentation

**Needs Improvement (< 70%)**
- Missing components
- Non-functional code
- Incomplete documentation
- No analysis

---

## 🎓 Learning Outcomes

By completing this project, you will have demonstrated:

✅ **Technical Skills**
- Multi-service GCP integration
- Data pipeline design
- SQL proficiency
- Pipeline orchestration
- Cloud infrastructure

✅ **Business Skills**
- Requirements analysis
- Solution design
- Project execution
- Communication
- Documentation

✅ **Best Practices**
- Error handling
- Monitoring
- Security
- Performance optimization
- Cost management

---

## 📚 Resources

- [GCP Architecture Guide](https://cloud.google.com/architecture)
- [Dataflow Templates](https://cloud.google.com/dataflow/docs/guides/templates)
- [BigQuery Best Practices](https://cloud.google.com/bigquery/docs/best-practices)
- [Looker Documentation](https://cloud.google.com/looker/docs)

---

## 💡 Tips for Success

1. **Start Small:** Get basic pipeline working first
2. **Test Early:** Validate data at each stage
3. **Document:** Write as you go
4. **Iterate:** Refine based on testing
5. **Present Well:** Practice your presentation
6. **Ask Questions:** Don't get stuck, ask for help

---

## 📝 Presentation Structure (15 minutes)

**Slide 1: Business Problem** (1 min)
- Problem statement
- Goals

**Slide 2: Architecture** (2 min)
- Diagram
- Technology choices

**Slides 3-4: Implementation** (3 min)
- Data pipeline
- Analytics queries

**Slide 5: Results** (2 min)
- Key findings
- Dashboards

**Slide 6: Challenges & Solutions** (2 min)
- What was difficult
- How you solved it

**Slide 7: Lessons & Future Work** (2 min)
- What you learned
- Next steps

**Q&A** (3 min)

---

## 🎯 Final Submission

Submit by [DATE]:

1. GitHub repo link with:
   - Code (pipelines, SQL, configs)
   - Documentation (README, architecture)
   - Sample data

2. Architecture documentation PDF

3. Analytics report (findings & insights)

4. Looker dashboard link (or export)

5. Presentation slides (PDF)

---

**Good luck with your capstone project!**

Remember: This is your opportunity to showcase everything you've learned.
Make it count! 🚀
