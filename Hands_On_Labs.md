# GCP L1 Training - Hands-On Labs
**Practical exercises for all modules**

---

## 📋 Lab Overview

| Lab | Module | Duration | Difficulty |
|-----|--------|----------|-----------|
| 1 | Fundamentals | 30 min | Beginner |
| 2 | Cloud Storage | 45 min | Beginner |
| 3 | BigQuery Basics | 1 hour | Beginner |
| 4 | BigQuery Advanced | 1.5 hours | Intermediate |
| 5 | Dataflow Batch | 1 hour | Intermediate |
| 6 | Dataflow Stream | 1 hour | Intermediate |
| 7 | Dataproc & Spark | 45 min | Intermediate |
| 8 | Pub/Sub Integration | 45 min | Intermediate |
| 9 | Data Lake Design | 1.5 hours | Intermediate |
| 10 | Capstone Project | 2 hours | Advanced |

---

## LAB 1: GCP Project Setup & Navigation
**Duration:** 30 minutes | **Module:** Fundamentals

### Objectives
- Create and configure a GCP project
- Enable required APIs
- Navigate the console
- Set up CLI tools

### Prerequisites
- Google Cloud Account
- gcloud CLI installed

### Steps

1. **Create Project**
   ```bash
   gcloud projects create gcp-training-project \
     --name="GCP Training Project"

   # Set as active
   gcloud config set project gcp-training-project
   ```

2. **Enable APIs**
   ```bash
   gcloud services enable \
     bigquery.googleapis.com \
     storage-api.googleapis.com \
     dataflow.googleapis.com \
     pubsub.googleapis.com \
     dataproc.googleapis.com \
     compute.googleapis.com \
     logging.googleapis.com \
     monitoring.googleapis.com
   ```

3. **Create Service Account**
   ```bash
   gcloud iam service-accounts create training-sa \
     --display-name="Training Service Account"

   gcloud projects add-iam-policy-binding gcp-training-project \
     --member=serviceAccount:training-sa@gcp-training-project.iam.gserviceaccount.com \
     --role=roles/editor
   ```

4. **Verify Setup**
   ```bash
   gcloud config list
   gcloud services list --enabled
   gcloud iam service-accounts list
   ```

### Deliverables
- ✅ Project created with ID
- ✅ All APIs enabled
- ✅ Service account configured
- ✅ CLI working locally

---

## LAB 2: Cloud Storage Operations
**Duration:** 45 minutes | **Module:** Cloud Storage

### Objectives
- Create and manage buckets
- Upload/download files
- Set access controls
- Configure lifecycle policies

### Steps

1. **Create Buckets**
   ```bash
   # Create main bucket
   gsutil mb \
     -p gcp-training-project \
     -l us-central1 \
     -b on \
     gs://training-data-raw-$(date +%s)

   # Create processed data bucket
   gsutil mb \
     -p gcp-training-project \
     -l us-central1 \
     gs://training-data-processed-$(date +%s)

   # List buckets
   gsutil ls
   ```

2. **Create Directory Structure**
   ```bash
   BUCKET="gs://training-data-raw-xxxx"

   gsutil -m mkdir -p \
     ${BUCKET}/customers/ \
     ${BUCKET}/products/ \
     ${BUCKET}/sales/ \
     ${BUCKET}/logs/
   ```

3. **Upload Sample Data**
   ```bash
   # Create sample CSV
   cat > customers.csv << EOF
   customer_id,name,email,country,signup_date
   1,Alice Johnson,alice@example.com,USA,2023-01-15
   2,Bob Smith,bob@example.com,UK,2023-02-20
   3,Charlie Brown,charlie@example.com,USA,2023-03-10
   EOF

   # Upload to bucket
   gsutil cp customers.csv ${BUCKET}/customers/
   ```

4. **Set Lifecycle Policy**
   ```bash
   cat > lifecycle.json << EOF
   {
     "lifecycle": [
       {
         "action": {"type": "Delete"},
         "condition": {"age": 90}
       },
       {
         "action": {"type": "SetStorageClass", "storageClass": "NEARLINE"},
         "condition": {"age": 30}
       }
     ]
   }
   EOF

   gsutil lifecycle set lifecycle.json ${BUCKET}
   ```

5. **Verify**
   ```bash
   gsutil ls -r ${BUCKET}
   gsutil stat ${BUCKET}/customers/customers.csv
   ```

### Deliverables
- ✅ Buckets created
- ✅ Files uploaded
- ✅ Lifecycle policy applied
- ✅ Verification successful

---

## LAB 3: BigQuery Basics
**Duration:** 1 hour | **Module:** BigQuery

### Objectives
- Create datasets and tables
- Load data
- Run basic SQL queries
- Understand schema design

### Steps

1. **Create Dataset**
   ```bash
   bq mk \
     --dataset \
     --description="Training dataset" \
     --location=US \
     training_db
   ```

2. **Create Tables**
   ```bash
   # Create customers table
   bq mk \
     --table \
     training_db.customers \
     customer_id:INTEGER,name:STRING,email:STRING,country:STRING,signup_date:DATE

   # Create sales table
   bq mk \
     --table \
     training_db.sales \
     sale_id:INTEGER,customer_id:INTEGER,amount:FLOAT64,sale_date:DATE \
     --time_partitioning_field sale_date
   ```

3. **Load Data**
   ```bash
   # Load customers
   bq load \
     training_db.customers \
     gs://training-data-raw-xxxx/customers/customers.csv \
     --skip_leading_rows=1 \
     --autodetect
   ```

4. **Run Queries**
   ```sql
   -- Query 1: Count customers
   SELECT COUNT(*) as total_customers FROM training_db.customers;

   -- Query 2: Customers by country
   SELECT country, COUNT(*) as count
   FROM training_db.customers
   GROUP BY country
   ORDER BY count DESC;

   -- Query 3: Sales analysis
   SELECT
     DATE(sale_date) as sale_day,
     COUNT(*) as num_sales,
     SUM(amount) as total_revenue,
     AVG(amount) as avg_sale
   FROM training_db.sales
   GROUP BY sale_day
   ORDER BY sale_day DESC;
   ```

5. **Verify Data**
   ```bash
   bq ls training_db
   bq show training_db.customers
   ```

### Deliverables
- ✅ Dataset created
- ✅ Tables created with proper schema
- ✅ Data loaded successfully
- ✅ Queries return results

---

## LAB 4: BigQuery Advanced - Nested Data & UDFs
**Duration:** 1.5 hours | **Module:** BigQuery

### Objectives
- Work with nested and repeated fields
- Create and use UDFs
- Optimize queries
- Use window functions

### Steps

1. **Create Table with Nested Data**
   ```sql
   CREATE TABLE training_db.events (
     event_id STRING NOT NULL,
     user_id INT64 NOT NULL,
     event_timestamp TIMESTAMP NOT NULL,
     event_type STRING NOT NULL,
     properties STRUCT<
       page_url STRING,
       device STRUCT<
         type STRING,
         os STRING,
         browser STRING
       >
     >,
     tags ARRAY<STRING>,
     value FLOAT64
   )
   PARTITION BY DATE(event_timestamp);
   ```

2. **Insert Sample Data**
   ```sql
   INSERT INTO training_db.events VALUES
   (
     'evt_001',
     1,
     CURRENT_TIMESTAMP(),
     'page_view',
     STRUCT(
       'https://example.com/products',
       STRUCT('mobile', 'iOS', 'Safari')
     ),
     ['promotion', 'mobile'],
     150.50
   );
   ```

3. **Query Nested Data**
   ```sql
   -- Access nested fields
   SELECT
     event_id,
     properties.page_url,
     properties.device.type,
     tags
   FROM training_db.events;

   -- Unnest arrays
   SELECT
     event_id,
     tag
   FROM training_db.events,
   UNNEST(tags) as tag;
   ```

4. **Create UDFs**
   ```sql
   -- SQL UDF for discount calculation
   CREATE TEMP FUNCTION calculate_discount(price FLOAT64, discount_pct INT64)
   RETURNS FLOAT64 AS (
     price * (1 - discount_pct / 100)
   );

   SELECT
     event_id,
     value,
     calculate_discount(value, 10) as discounted_value
   FROM training_db.events;
   ```

5. **Window Functions**
   ```sql
   SELECT
     event_id,
     user_id,
     event_timestamp,
     value,
     ROW_NUMBER() OVER (
       PARTITION BY user_id
       ORDER BY event_timestamp DESC
     ) as event_rank,
     SUM(value) OVER (
       PARTITION BY user_id
       ORDER BY event_timestamp
       ROWS BETWEEN 9 PRECEDING AND CURRENT ROW
     ) as rolling_10_events_sum
   FROM training_db.events;
   ```

### Deliverables
- ✅ Nested table created
- ✅ Sample data inserted
- ✅ Queries work correctly
- ✅ UDFs created and tested

---

## LAB 5: Dataflow Batch Processing
**Duration:** 1 hour | **Module:** Dataflow

### Objectives
- Build a batch processing pipeline
- Read from GCS
- Transform data
- Write to BigQuery

### Steps

1. **Setup Python Environment**
   ```bash
   python -m venv dataflow-env
   source dataflow-env/bin/activate
   pip install apache-beam[gcp]==2.50.0
   ```

2. **Create Pipeline Script**
   ```python
   # pipeline.py
   import apache_beam as beam
   import json
   from apache_beam.options.pipeline_options import PipelineOptions

   class ParseCSVFn(beam.DoFn):
       def process(self, element):
           parts = element.split(',')
           yield {
               'customer_id': int(parts[0]),
               'name': parts[1],
               'email': parts[2],
               'country': parts[3],
               'signup_date': parts[4]
           }

   def run_batch_pipeline():
       options = PipelineOptions(
           project='gcp-training-project',
           runner='DirectRunner',  # Use DataflowRunner for cloud
           temp_location='gs://training-data-processed/temp'
       )

       with beam.Pipeline(options=options) as p:
           (p
            | 'ReadCSV' >> beam.io.ReadFromText('gs://training-data-raw/customers/customers.csv')
            | 'SkipHeader' >> beam.Filter(lambda x: not x.startswith('customer_id'))
            | 'ParseCSV' >> beam.ParDo(ParseCSVFn())
            | 'WriteToBQ' >> beam.io.WriteToBigQuery(
                'gcp-training-project:training_db.customers_batch',
                schema='customer_id:INTEGER,name:STRING,email:STRING,country:STRING,signup_date:STRING',
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED
            )
           )

   if __name__ == '__main__':
       run_batch_pipeline()
   ```

3. **Run Locally**
   ```bash
   python pipeline.py
   ```

4. **Run on Dataflow**
   ```bash
   python pipeline.py \
     --runner=DataflowRunner \
     --project=gcp-training-project \
     --region=us-central1 \
     --staging_location=gs://training-data-processed/staging \
     --temp_location=gs://training-data-processed/temp
   ```

### Deliverables
- ✅ Pipeline runs locally
- ✅ Data loads into BigQuery
- ✅ Job completes successfully

---

## LAB 6: Dataflow Stream Processing
**Duration:** 1 hour | **Module:** Dataflow

### Objectives
- Build a streaming pipeline
- Use Pub/Sub as source
- Apply windowing
- Write to BigQuery

### Steps

1. **Create Pub/Sub Topic**
   ```bash
   gcloud pubsub topics create events-topic
   gcloud pubsub subscriptions create events-sub --topic=events-topic
   ```

2. **Create Streaming Pipeline**
   ```python
   # streaming_pipeline.py
   import apache_beam as beam
   import json
   from apache_beam.options.pipeline_options import PipelineOptions, StandardOptions

   def run_streaming():
       options = PipelineOptions()
       options.view_as(StandardOptions).streaming = True

       with beam.Pipeline(options=options) as p:
           (p
            | 'ReadPubSub' >> beam.io.ReadFromPubSub(
                topic='projects/gcp-training-project/topics/events-topic'
            )
            | 'ParseJSON' >> beam.Map(lambda x: json.loads(x))
            | 'Window' >> beam.WindowInto(beam.window.FixedWindows(60))
            | 'Count' >> beam.combiners.Count.Globally()
            | 'WriteToBQ' >> beam.io.WriteToBigQuery(
                'gcp-training-project:training_db.event_metrics',
                schema='window:TIMESTAMP,event_count:INTEGER'
            )
           )

   if __name__ == '__main__':
       run_streaming()
   ```

3. **Test with Sample Messages**
   ```bash
   # Publish test messages
   gcloud pubsub topics publish events-topic \
     --message='{"event_id": "e1", "user_id": 1, "type": "click"}'

   gcloud pubsub topics publish events-topic \
     --message='{"event_id": "e2", "user_id": 2, "type": "purchase"}'
   ```

4. **Monitor Pipeline**
   ```bash
   gcloud dataflow jobs list --region=us-central1
   gcloud dataflow jobs describe JOB_ID --region=us-central1
   ```

### Deliverables
- ✅ Pub/Sub topic created
- ✅ Streaming pipeline deployed
- ✅ Messages processed
- ✅ Results in BigQuery

---

## LAB 7: Dataproc & Spark Jobs
**Duration:** 45 minutes | **Module:** Dataproc

### Objectives
- Create a Dataproc cluster
- Submit Spark job
- Query results

### Steps

1. **Create Cluster**
   ```bash
   gcloud dataproc clusters create training-cluster \
     --region=us-central1 \
     --num-workers=2 \
     --worker-machine-type=n1-standard-2 \
     --master-machine-type=n1-standard-2
   ```

2. **Create Spark Script**
   ```python
   # spark_job.py
   from pyspark.sql import SparkSession

   spark = SparkSession.builder \
       .appName("TrainingJob") \
       .getOrCreate()

   # Read from GCS
   df = spark.read.csv('gs://training-data-raw/customers/customers.csv', header=True)

   # Transform
   df_processed = df.filter(df.country == 'USA') \
       .select('customer_id', 'name', 'email') \
       .coalesce(1)

   # Write to GCS
   df_processed.write.mode('overwrite') \
       .csv('gs://training-data-processed/spark-output')

   spark.stop()
   ```

3. **Submit Job**
   ```bash
   gcloud dataproc jobs submit spark spark_job.py \
     --cluster=training-cluster \
     --region=us-central1
   ```

4. **Verify Results**
   ```bash
   gsutil ls gs://training-data-processed/spark-output/
   gsutil cat gs://training-data-processed/spark-output/part-*.csv
   ```

### Deliverables
- ✅ Cluster created
- ✅ Job submitted
- ✅ Results in GCS

---

## LAB 8: Pub/Sub Integration
**Duration:** 45 minutes | **Module:** Pub/Sub

### Objectives
- Create topics and subscriptions
- Publish/subscribe messages
- Integrate with Dataflow

### Steps

1. **Create Topic & Subscription**
   ```bash
   gcloud pubsub topics create training-events
   gcloud pubsub subscriptions create training-events-sub \
     --topic=training-events
   ```

2. **Publish Messages**
   ```bash
   gcloud pubsub topics publish training-events \
     --message='{"user": "user1", "action": "login"}'

   gcloud pubsub topics publish training-events \
     --message='{"user": "user2", "action": "purchase"}'
   ```

3. **Pull Messages**
   ```bash
   gcloud pubsub subscriptions pull training-events-sub --limit=5
   ```

4. **Create Dataflow Pipeline**
   ```python
   import apache_beam as beam

   with beam.Pipeline() as p:
       (p
        | 'Read' >> beam.io.ReadFromPubSub(topic='training-events')
        | 'Log' >> beam.Map(print)
       )
   ```

### Deliverables
- ✅ Topic and subscription created
- ✅ Messages published
- ✅ Messages consumed

---

## LAB 9: Data Lake Architecture Design
**Duration:** 1.5 hours | **Module:** Data Lake Architecture

### Objectives
- Design a data lake
- Implement medallion architecture
- Create data transformation pipeline

### Steps

1. **Create Bucket Structure**
   ```bash
   BUCKET="gs://training-data-lake-$(date +%s)"

   gsutil mb ${BUCKET}

   # Create medallion zones
   gsutil -m mkdir -p \
     ${BUCKET}/bronze/raw-data/ \
     ${BUCKET}/silver/cleaned-data/ \
     ${BUCKET}/gold/analytics-ready/
   ```

2. **Bronze Layer - Raw Data**
   ```bash
   # Simulate raw data ingestion
   cat > raw_events.jsonl << EOF
   {"event_id": "e1", "user_id": 1, "action": "login", "timestamp": "2024-01-15T10:00:00Z"}
   {"event_id": "e2", "user_id": 2, "action": "purchase", "timestamp": "2024-01-15T10:05:00Z"}
   EOF

   gsutil cp raw_events.jsonl ${BUCKET}/bronze/raw-data/
   ```

3. **Silver Layer - Data Cleaning**
   ```python
   # Create BigQuery dataset for silver layer
   bq mk training_db_silver

   # Create cleaned view
   bq query << 'EOF'
   CREATE OR REPLACE TABLE training_db_silver.events_cleaned AS
   SELECT
     CAST(event_id AS STRING) as event_id,
     CAST(user_id AS INT64) as user_id,
     action,
     PARSE_TIMESTAMP('%Y-%m-%dT%H:%M:%SZ', timestamp) as event_timestamp
   FROM training_db.events_raw
   WHERE user_id IS NOT NULL
     AND event_id IS NOT NULL;
   EOF
   ```

4. **Gold Layer - Analytics Ready**
   ```sql
   CREATE OR REPLACE TABLE training_db_gold.user_activity AS
   SELECT
     user_id,
     COUNT(*) as total_events,
     COUNT(DISTINCT action) as unique_actions,
     MAX(event_timestamp) as last_event_time,
     CURRENT_TIMESTAMP() as layer_update_timestamp
   FROM training_db_silver.events_cleaned
   GROUP BY user_id;
   ```

### Deliverables
- ✅ Bucket structure created
- ✅ Raw data in bronze
- ✅ Cleaned data in silver
- ✅ Analytics-ready data in gold

---

## LAB 10: Capstone Project
**Duration:** 2 hours | **Module:** Capstone

### Project: End-to-End E-Commerce Analytics Platform

### Objectives
- Integrate all services
- Build complete solution
- Present results

### Scenario
Build a platform to analyze customer purchases, identify top customers and products, and provide real-time dashboards.

### Architecture
```
Raw Data (GCS)
    ↓
Dataflow (Transform)
    ↓
BigQuery (Analytics)
    ↓
Looker (Visualize)
```

### Implementation Steps

1. **Setup** (15 min)
   - Create buckets and datasets
   - Upload sample data

2. **Build Ingestion Pipeline** (30 min)
   - Create Dataflow job
   - Transform and validate

3. **Create Analytics Views** (30 min)
   - Write BigQuery SQL
   - Create materialized views

4. **Build Dashboard** (30 min)
   - Connect Looker to BigQuery
   - Create visualizations

5. **Present Results** (15 min)
   - Show architecture
   - Demo dashboard
   - Explain decisions

### Deliverables
- ✅ End-to-end pipeline working
- ✅ Data in BigQuery
- ✅ Dashboard in Looker
- ✅ Documentation

---

## 📝 Lab Completion Checklist

- [ ] All 10 labs completed
- [ ] Each lab verified successfully
- [ ] All deliverables met
- [ ] Code documented
- [ ] Screenshots taken
- [ ] Issues troubleshot

---

## 🎓 Lab Summary

Complete all labs to:
- Gain hands-on experience
- Understand service integration
- Build portfolio projects
- Prepare for certification

**Good luck with your labs!**
