# MODULE 1: GCP Data Services Fundamentals
**Duration:** 2 hours | **Difficulty:** Beginner

---

## 🎯 Learning Objectives

By the end of this module, you will:
- Understand GCP's data services ecosystem
- Know when to use each service
- Understand basic pricing models
- Navigate the GCP Console
- Set up a GCP project for hands-on labs

---

## 📚 Content

### 1.1 GCP Data Services Ecosystem

#### Overview Diagram
```
┌─────────────────────────────────────────────────┐
│           GCP Data Services Ecosystem            │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─────────────────────────────────────────┐  │
│  │       INGESTION & MESSAGING             │  │
│  │  • Pub/Sub  • Cloud Tasks               │  │
│  │  • Datastream  • Transfer Service       │  │
│  └─────────────────────────────────────────┘  │
│                      ↓                         │
│  ┌─────────────────────────────────────────┐  │
│  │     PROCESSING & TRANSFORMATION         │  │
│  │  • Dataflow  • Dataproc  • Vertex AI    │  │
│  └─────────────────────────────────────────┘  │
│                      ↓                         │
│  ┌─────────────────────────────────────────┐  │
│  │      STORAGE & DATABASES                │  │
│  │  • Cloud Storage  • BigQuery             │  │
│  │  • Cloud SQL  • Firestore  • Bigtable   │  │
│  └─────────────────────────────────────────┘  │
│                      ↓                         │
│  ┌─────────────────────────────────────────┐  │
│  │    ANALYTICS & VISUALIZATION            │  │
│  │  • BigQuery  • Looker  • Data Studio    │  │
│  └─────────────────────────────────────────┘  │
│                                                 │
└─────────────────────────────────────────────────┘
```

#### Service Categories

**1. Data Ingestion & Messaging**
- **Cloud Pub/Sub:** Asynchronous messaging service
- **Cloud Datastream:** Real-time data replication
- **Cloud Transfer Service:** Bulk data transfer
- **Cloud Tasks:** Managed task queues

**2. Data Processing**
- **Dataflow:** Serverless ETL/stream processing (Apache Beam)
- **Dataproc:** Managed Hadoop/Spark clusters
- **Vertex AI:** Machine learning platform
- **Cloud Functions:** Event-driven processing

**3. Data Storage**
- **Cloud Storage:** Object storage (unstructured data)
- **BigQuery:** Data warehouse (structured data)
- **Cloud SQL:** Managed relational databases
- **Firestore:** NoSQL document database
- **Bigtable:** Wide-column NoSQL database

**4. Analytics & BI**
- **BigQuery:** SQL-based analytics
- **Looker:** Business Intelligence platform
- **Data Studio:** Free visualization tool
- **BigQuery BI Engine:** In-memory analysis

---

### 1.2 Key Concepts

#### Data Warehouse vs Data Lake vs Data Lakehouse

| Aspect | Data Warehouse | Data Lake | Data Lakehouse |
|--------|---|---|---|
| **Structure** | Structured | Semi/Unstructured | Both |
| **Schema** | Predefined | Schema-on-read | Flexible |
| **Tool** | BigQuery | Cloud Storage | BigQuery + GCS |
| **Best For** | Analytics | Raw data | Modern analytics |

#### The Data Pipeline Architecture

```
Source Systems
     ↓
[Ingestion Layer] - Pub/Sub, Datastream
     ↓
[Raw Zone - Bronze] - Cloud Storage (GCS)
     ↓
[Processing Layer] - Dataflow, Dataproc
     ↓
[Processed Zone - Silver] - Cloud Storage
     ↓
[Transformation Layer] - BigQuery SQL
     ↓
[Analytics Zone - Gold] - BigQuery Tables
     ↓
[Visualization] - Looker, Data Studio
```

#### GCP Project Structure

```
Organization
    ├── Project 1 (Production)
    │   ├── Datasets
    │   ├── Buckets
    │   ├── Clusters
    │   └── Jobs
    ├── Project 2 (Development)
    │   ├── Datasets
    │   ├── Buckets
    │   ├── Clusters
    │   └── Jobs
    └── Project 3 (Sandbox)
        └── Resources for experimentation
```

---

### 1.3 Pricing Model Fundamentals

#### Cloud Storage Pricing
```
- Storage Cost: ~$0.020 per GB per month (standard)
- Retrieval Cost: Variable by class
- Operations Cost: Minimal
Example: 1 TB stored = ~$20/month
```

#### BigQuery Pricing
```
- Analysis: $6.25 per TB scanned
- Storage: $0.02 per GB per month
- Streaming Inserts: $6.25 per 100M rows
Example: 100 GB table, 10 TB scanned = $62.50
```

#### Dataflow Pricing
```
- Batch: $0.165 per vCPU-hour
- Streaming: $0.125 per vCPU-hour
- Flex Slots: $4 per hour (batch) / $6 per hour (stream)
Example: 1 vCPU for 1 hour = $0.165
```

#### Dataproc Pricing
```
- Cluster: $0.01-0.35 per hour (per node)
- Premium Image: +0.05 per hour
- Storage: Same as GCS
Example: 5-node cluster for 1 hour = ~$0.20
```

#### Cost Optimization Tips
1. Use **on-demand** for flexibility
2. Use **commitments** for predictable workloads
3. Filter early (before scanning large datasets)
4. Use **slots** for consistent streaming
5. Schedule jobs during **off-peak hours**
6. Set **storage lifecycle policies**

---

### 1.4 Selecting the Right Service

#### Decision Tree

```
Do you need to store data?
├─ Unstructured/Files → Cloud Storage
├─ Structured/Relational → BigQuery or Cloud SQL
├─ Semi-structured/NoSQL → Firestore or Bigtable
└─ Time-series → Bigtable or BigQuery

Do you need to process data?
├─ ETL/Batch → Dataflow or Dataproc
├─ Streaming → Dataflow (Streaming)
├─ ML → Vertex AI
└─ Query/Analytics → BigQuery

Do you need messaging?
├─ Real-time pub/sub → Cloud Pub/Sub
├─ Task queue → Cloud Tasks
└─ CDC replication → Datastream
```

#### Service Comparison Matrix

| Service | Batch | Streaming | SQL | Scale | Cost |
|---------|-------|-----------|-----|-------|------|
| Dataflow | ✅ | ✅ | ❌ | ⭐⭐⭐⭐⭐ | $$$ |
| Dataproc | ✅ | ⚠️ | ✅ | ⭐⭐⭐⭐ | $$ |
| BigQuery | ✅ | ⚠️ | ✅✅✅ | ⭐⭐⭐⭐⭐ | $$$ |
| Cloud SQL | ❌ | ❌ | ✅ | ⭐⭐ | $ |

---

### 1.5 Architecture Patterns

#### Batch Processing Pipeline
```
GCS (Raw Data)
    ↓
Dataflow (Batch Job)
    ↓
BigQuery (Raw Dataset)
    ↓
BigQuery (Transformation)
    ↓
Looker (Visualization)
```

#### Streaming Pipeline
```
Pub/Sub (Messages)
    ↓
Dataflow (Streaming)
    ↓
BigQuery (Real-time Table)
    ↓
Data Studio (Live Dashboard)
```

#### Hybrid Architecture
```
Pub/Sub (Real-time) ──┐
                       ├─→ Dataflow ─→ BigQuery
Cloud Storage (Batch) ─┤
                       └─→ Dataproc ──→
```

---

## 🔧 Hands-on: GCP Project Setup & Navigation

### Objective
Set up a GCP project and familiarize yourself with the console.

### Prerequisites
- Google Cloud Account
- Basic console knowledge

### Steps

1. **Create a GCP Project**
   ```bash
   # Via Console: Cloud Console → Select Project → Create New
   # Via CLI:
   gcloud projects create my-data-project \
     --name="My Data Project" \
     --organization-id=ORGANIZATION_ID

   # Set as active project
   gcloud config set project my-data-project
   ```

2. **Enable Required APIs**
   ```bash
   gcloud services enable \
     bigquery.googleapis.com \
     dataflow.googleapis.com \
     storage-api.googleapis.com \
     pubsub.googleapis.com \
     dataproc.googleapis.com \
     compute.googleapis.com
   ```

3. **Create a Service Account**
   ```bash
   gcloud iam service-accounts create data-sa \
     --display-name="Data Pipeline Service Account"

   # Grant necessary roles
   gcloud projects add-iam-policy-binding my-data-project \
     --member=serviceAccount:data-sa@my-data-project.iam.gserviceaccount.com \
     --role=roles/editor
   ```

4. **Create a Cloud Storage Bucket**
   ```bash
   gsutil mb gs://my-data-bucket-unique-name/

   # Create directories
   gsutil -m mkdir -p \
     gs://my-data-bucket-unique-name/raw/ \
     gs://my-data-bucket-unique-name/processed/
   ```

5. **Create a BigQuery Dataset**
   ```bash
   bq mk --dataset \
     --description="Raw data dataset" \
     --location=US \
     my_data_project:raw_data
   ```

6. **Verify Setup**
   ```bash
   # List projects
   gcloud projects list

   # List buckets
   gsutil ls

   # List datasets
   bq ls
   ```

### Expected Output
- ✅ Project created and active
- ✅ All APIs enabled
- ✅ Service account created
- ✅ Cloud Storage bucket created
- ✅ BigQuery dataset created

---

## ❓ Quiz

1. Which service would you use for real-time data ingestion?
   - A) Cloud Storage
   - B) Cloud Pub/Sub
   - C) BigQuery
   - **D) B** ✅

2. BigQuery charges per:
   - A) GB stored per month
   - B) Query time
   - C) **TB scanned** ✅
   - D) Number of queries

3. What's the main difference between Cloud Storage and BigQuery?
   - Cloud Storage: Object storage for unstructured data
   - BigQuery: Data warehouse for structured SQL queries

4. Which of these is NOT a GCP data service?
   - A) Dataflow
   - B) **Redshift** ✅ (This is AWS)
   - C) BigQuery
   - D) Dataproc

---

## 📚 Additional Resources

- [GCP Data Services Overview](https://cloud.google.com/products/databases)
- [Choosing Your Data Solution](https://cloud.google.com/architecture/big-data-analytics-gcp)
- [GCP Pricing Calculator](https://cloud.google.com/products/calculator)
- [GCP Console Documentation](https://cloud.google.com/docs/overview)

---

## ✅ Summary

- GCP offers a comprehensive suite of data services
- Each service has specific use cases
- Pricing is transparent and scalable
- Proper architecture design is crucial
- Always start with clear requirements

**Next Module:** Cloud Storage Deep Dive
