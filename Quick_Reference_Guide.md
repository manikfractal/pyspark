# GCP Data Services - Quick Reference Guide
**Handy reference for common tasks and commands**

---

## 🔧 Common CLI Commands

### Project & Authentication

```bash
# Set active project
gcloud config set project PROJECT_ID

# List projects
gcloud projects list

# Authenticate
gcloud auth login
gcloud auth application-default login

# Check current configuration
gcloud config list
```

### Cloud Storage (gsutil)

```bash
# List buckets
gsutil ls

# Create bucket
gsutil mb gs://bucket-name

# Upload file
gsutil cp local-file gs://bucket-name/

# Upload directory recursively
gsutil -m cp -r ./local-dir gs://bucket-name/

# List files
gsutil ls gs://bucket-name/

# Download file
gsutil cp gs://bucket-name/file local-file

# Delete file
gsutil rm gs://bucket-name/file

# Delete bucket
gsutil -m rm -r gs://bucket-name
```

### BigQuery (bq)

```bash
# List datasets
bq ls

# Create dataset
bq mk --dataset dataset_name

# List tables
bq ls dataset_name

# Show table schema
bq show dataset_name.table_name

# Run query
bq query --sql='SELECT * FROM dataset.table LIMIT 10'

# Export table to GCS
bq extract dataset_name.table_name gs://bucket/export/*.csv

# Load data into table
bq load dataset_name.table_name gs://bucket/data.csv

# Delete table
bq rm dataset_name.table_name

# Show query cost estimate
bq query --dry_run 'SELECT * FROM dataset.table'
```

### Dataflow

```bash
# Run pipeline locally
python pipeline.py --runner=DirectRunner

# Run on Dataflow
python pipeline.py \
  --runner=DataflowRunner \
  --project=PROJECT_ID \
  --region=us-central1 \
  --staging_location=gs://bucket/staging

# List jobs
gcloud dataflow jobs list --region=us-central1

# Show job details
gcloud dataflow jobs describe JOB_ID --region=us-central1

# Cancel job
gcloud dataflow jobs cancel JOB_ID --region=us-central1
```

### Dataproc

```bash
# Create cluster
gcloud dataproc clusters create my-cluster \
  --region=us-central1 \
  --num-workers=2 \
  --worker-machine-type=n1-standard-2

# Submit Spark job
gcloud dataproc jobs submit spark job-script.py \
  --cluster=my-cluster \
  --region=us-central1

# Delete cluster
gcloud dataproc clusters delete my-cluster --region=us-central1

# List clusters
gcloud dataproc clusters list --region=us-central1
```

### Pub/Sub

```bash
# Create topic
gcloud pubsub topics create my-topic

# Create subscription
gcloud pubsub subscriptions create my-subscription \
  --topic=my-topic

# Publish message
gcloud pubsub topics publish my-topic --message="Hello"

# Pull messages
gcloud pubsub subscriptions pull my-subscription --auto-ack

# Delete topic
gcloud pubsub topics delete my-topic
```

---

## 📊 BigQuery SQL Snippets

### Create Table

```sql
CREATE OR REPLACE TABLE dataset.table (
  id INT64 NOT NULL,
  name STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  metadata JSON
)
PARTITION BY DATE(created_at)
CLUSTER BY id;
```

### Common Queries

```sql
-- Count distinct
SELECT COUNT(DISTINCT user_id) FROM events;

-- Aggregation with filtering
SELECT
  DATE(timestamp) as date,
  COUNT(*) as count
FROM events
WHERE timestamp >= TIMESTAMP('2024-01-01')
GROUP BY date
ORDER BY date DESC;

-- Window function
SELECT
  user_id,
  event_date,
  events_that_day,
  ROW_NUMBER() OVER (
    PARTITION BY user_id
    ORDER BY event_date DESC
  ) as rank
FROM (
  SELECT
    user_id,
    DATE(timestamp) as event_date,
    COUNT(*) as events_that_day
  FROM events
  GROUP BY user_id, event_date
);

-- Nested data unnesting
SELECT
  event_id,
  user_id,
  property
FROM events,
UNNEST(properties) AS property
WHERE DATE(timestamp) = CURRENT_DATE();

-- Date arithmetic
SELECT
  *
FROM events
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY);

-- String operations
SELECT
  *
FROM users
WHERE email LIKE '%@gmail.com'
  AND CHAR_LENGTH(name) > 5;
```

### Performance Queries

```sql
-- Check table size
SELECT
  table_name,
  ROUND(size_bytes/1024/1024/1024, 2) as size_gb,
  ROUND(size_bytes/1024/1024/1024 * 6.25, 2) as estimated_query_cost
FROM dataset.__TABLES__
ORDER BY size_bytes DESC;

-- Estimate query cost (DRY RUN)
-- Run with --dry_run flag in bq command

-- Check partition pruning
EXPLAIN SELECT * FROM table WHERE DATE(timestamp) = '2024-01-15';
```

---

## 🔐 IAM Roles

### Common Roles

```bash
# Viewer (read-only)
roles/viewer

# Editor (read-write)
roles/editor

# Dataflow Admin
roles/dataflow.admin

# BigQuery Admin
roles/bigquery.admin

# Cloud Storage Admin
roles/storage.admin

# Pub/Sub Admin
roles/pubsub.admin

# Dataproc Worker
roles/dataproc.worker
```

### Grant Role

```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member=serviceAccount:SA_EMAIL \
  --role=ROLE_NAME
```

---

## 💰 Cost Optimization Tips

### BigQuery

```sql
-- ✅ Good: Column filtering
SELECT id, name, email FROM table;

-- ❌ Bad: Select all
SELECT * FROM table;

-- ✅ Good: Partition pruning
SELECT * FROM table WHERE DATE(timestamp) = '2024-01-15';

-- ❌ Bad: Full table scan
SELECT * FROM table;

-- ✅ Good: Approximate queries
SELECT APPROX_COUNT_DISTINCT(user_id) FROM events;

-- ✅ Good: Use materialized views
CREATE MATERIALIZED VIEW daily_summary AS SELECT ...;
```

### Dataflow

```python
# Use Flex Slots for consistent streaming
options.view_as(WorkerOptions).use_public_ips = False

# Enable autoscaling
options.view_as(WorkerOptions).max_num_workers = 100
options.view_as(WorkerOptions).min_num_workers = 2

# Use preemptible workers for batch
options.view_as(WorkerOptions).machine_type = 'n1-standard-2'
```

### Cloud Storage

```bash
# Set lifecycle policy to delete old data
gsutil lifecycle set - gs://bucket <<EOF
{
  "lifecycle": [
    {
      "action": {"type": "Delete"},
      "condition": {"age": 90}
    }
  ]
}
EOF
```

---

## 🐛 Troubleshooting

### BigQuery Issues

| Issue | Solution |
|-------|----------|
| Query timeout | Add LIMIT, filter by partition, reduce columns |
| Column not found | Check spelling, use ` for reserved keywords |
| JSON parsing error | Validate JSON format, use SAFE functions |
| Quota exceeded | Use slots, wait for quota reset |

### Dataflow Issues

| Issue | Solution |
|-------|----------|
| Pipeline fails | Check worker logs in Cloud Logging |
| Out of memory | Increase worker machine type |
| Slow pipeline | Check Dataflow job graph, optimize transforms |
| Cost overruns | Set max workers, use Flex Slots |

### Cloud Storage Issues

| Issue | Solution |
|-------|----------|
| Permission denied | Check IAM permissions, bucket policies |
| File not found | Check path spelling, bucket exists |
| Slow transfer | Use parallel uploads (-m), check region |

---

## 📈 Monitoring

### View Logs

```bash
# Dataflow logs
gcloud logging read "resource.type=dataflow_step AND resource.labels.job_id=JOB_ID"

# BigQuery logs
gcloud logging read "resource.type=bigquery_project"

# Cloud Storage logs
gcloud logging read "resource.type=gcs_bucket AND resource.labels.bucket_name=BUCKET"
```

### Metrics

```bash
# View metrics in Cloud Monitoring console
# Or query via API:
gcloud monitoring time-series list \
  --filter='resource.type="dataflow_step"'
```

---

## 🔗 Integration Examples

### BigQuery to Looker

```sql
-- Create view for Looker
CREATE VIEW looker_users AS
SELECT
  user_id,
  user_name,
  email,
  created_date,
  CURRENT_DATE() as _fivetran_synced
FROM users;
```

### Pub/Sub to BigQuery

```python
# Via Dataflow template
gcloud dataflow jobs create my-job \
  --gcs-location=gs://dataflow-templates/latest/PubSub_to_BigQuery \
  --parameters=inputTopic=projects/PROJECT/topics/TOPIC \
  --parameters=outputTableSpec=PROJECT:DATASET.TABLE
```

### GCS to BigQuery

```bash
# Direct load
bq load dataset.table gs://bucket/*.csv schema.json

# Via query
CREATE OR REPLACE EXTERNAL TABLE dataset.external_table
OPTIONS (
  format = 'CSV',
  uris = ['gs://bucket/*.csv'],
  skip_leading_rows = 1
);
```

---

## 📚 Useful Links

- [GCP Console](https://console.cloud.google.com)
- [Cloud SDK Documentation](https://cloud.google.com/sdk/docs)
- [BigQuery Documentation](https://cloud.google.com/bigquery/docs)
- [Dataflow Documentation](https://cloud.google.com/dataflow/docs)
- [Pub/Sub Documentation](https://cloud.google.com/pubsub/docs)
- [Cloud Storage Documentation](https://cloud.google.com/storage/docs)
- [Pricing Calculator](https://cloud.google.com/products/calculator)

---

## 🎯 Cheat Sheet Summary

| Task | Command/Query |
|------|---|
| Create bucket | `gsutil mb gs://name` |
| Upload file | `gsutil cp file gs://bucket/` |
| List tables | `bq ls dataset` |
| Run query | `bq query 'SELECT ...'` |
| Create cluster | `gcloud dataproc clusters create NAME` |
| Submit job | `gcloud dataproc jobs submit spark script.py` |
| Create topic | `gcloud pubsub topics create TOPIC` |
| Publish message | `gcloud pubsub topics publish TOPIC --message='...'` |

---

**Keep this guide handy for quick reference!**
