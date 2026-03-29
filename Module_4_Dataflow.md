# MODULE 4: Google Cloud Dataflow - ETL & Stream Processing
**Duration:** 2.5 hours | **Difficulty:** Intermediate-Advanced

---

## 🎯 Learning Objectives

By the end of this module, you will:
- Understand Apache Beam and Dataflow architecture
- Build batch processing pipelines
- Implement streaming pipelines
- Apply windowing strategies
- Handle stateful processing
- Deploy and monitor pipelines

---

## 📚 Content

### 4.1 Apache Beam & Dataflow Architecture

#### What is Dataflow?

Dataflow is a fully-managed service for executing:
- **Apache Beam pipelines** (batch & stream)
- **Auto-scaling** based on workload
- **Unified model** for batch and stream
- **Serverless** infrastructure

#### Architecture Components

```
┌────────────────────────────────┐
│   Apache Beam Pipeline         │
│  (Local SDK development)       │
└──────────────┬─────────────────┘
               ↓
┌────────────────────────────────┐
│   Cloud Dataflow Runner        │
│  (Distributed execution)       │
└──────────────┬─────────────────┘
               ↓
┌────────────────────────────────┐
│   Worker Instances             │
│  (Compute Engine VMs)          │
└──────────────┬─────────────────┘
               ↓
┌────────────────────────────────┐
│   Cloud Storage / BigQuery      │
│   Pub/Sub / Cloud SQL          │
│  (Data sinks)                  │
└────────────────────────────────┘
```

#### Key Concepts

**PCollection**
- Immutable collection of data
- Distributed across workers
- Can be bounded (batch) or unbounded (stream)

**Transform**
- Operation on PCollection
- ParDo, GroupByKey, Combine, Flatten, etc.

**PTransform**
- Reusable pipeline component
- Combines multiple transforms

**Pipeline**
- DAG (Directed Acyclic Graph)
- Specifies entire data flow

---

### 4.2 Batch Processing Pipeline

#### Basic Batch Pipeline Template

```python
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions

class UppercaseFn(beam.DoFn):
    """Custom transform function."""
    def process(self, element):
        yield element.upper()

def run_batch_pipeline(argv=None):
    # Define pipeline options
    options = PipelineOptions(
        project='your-project',
        runner='DataflowRunner',
        region='us-central1',
        staging_location='gs://your-bucket/staging',
        temp_location='gs://your-bucket/temp',
        max_num_workers=10
    )

    # Create pipeline
    with beam.Pipeline(options=options) as p:
        # Read from Cloud Storage
        lines = (
            p
            | 'ReadFile' >> beam.io.ReadFromText('gs://your-bucket/input/*.txt')
            | 'ToUppercase' >> beam.ParDo(UppercaseFn())
            | 'CountWords' >> beam.combiners.Count.Globally()
            # Write results
            | 'WriteResults' >> beam.io.WriteToText('gs://your-bucket/output/')
        )

if __name__ == '__main__':
    run_batch_pipeline()
```

#### Common Transforms

```python
# Read data
| 'Read' >> beam.io.ReadFromText('gs://bucket/file.txt')
| 'ReadBQ' >> beam.io.ReadFromBigQuery(query=query_string)
| 'ReadGCS' >> beam.io.ReadFromText('gs://bucket/*.csv')

# Process elements
| 'ExtractWords' >> beam.FlatMap(lambda line: line.split())
| 'LowercaseWords' >> beam.Map(lambda word: word.lower())
| 'FilterLong' >> beam.Filter(lambda word: len(word) > 3)

# Aggregate
| 'Combine' >> beam.combiners.Count.Globally()
| 'GroupByKey' >> beam.GroupByKey()
| 'CountPerKey' >> beam.combiners.Count.PerKey()

# Write data
| 'WriteText' >> beam.io.WriteToText('gs://bucket/output/')
| 'WriteBQ' >> beam.io.WriteToBigQuery(
    'project:dataset.table',
    schema='id:INTEGER,name:STRING',
    create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED
)
```

#### Complete Word Count Example

```python
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
import re

def run_wordcount(argv=None):
    options = PipelineOptions()

    with beam.Pipeline(options=options) as p:
        (p
         | 'read' >> beam.io.ReadFromText('gs://cloud-samples-data/dataflow/shakespeare/kinglear.txt')
         | 'split' >> beam.FlatMap(lambda x: re.findall(r'[A-Za-z\']+', x))
         | 'lowercase' >> beam.Map(lambda x: x.lower())
         | 'count' >> beam.combiners.Count.PerElement()
         | 'format' >> beam.Map(lambda x: '%s,%s' % (x[0], x[1]))
         | 'write' >> beam.io.WriteToText('gs://your-bucket/results/')
        )

if __name__ == '__main__':
    run_wordcount()
```

---

### 4.3 Streaming Pipeline

#### Basic Streaming Pipeline

```python
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
from apache_beam.options.pipeline_options import StandardOptions

def run_streaming_pipeline():
    options = PipelineOptions()
    options.view_as(StandardOptions).streaming = True

    with beam.Pipeline(options=options) as pipeline:
        # Read from Pub/Sub
        messages = (
            pipeline
            | 'ReadFromPubSub' >> beam.io.ReadFromPubSub(topic='projects/PROJECT_ID/topics/TOPIC_ID')
            | 'DecodeMessage' >> beam.Map(lambda x: x.decode('utf-8'))
            # Process messages
            | 'WindowByTime' >> beam.WindowInto(
                beam.window.FixedWindows(60)  # 60-second windows
            )
            # Write to BigQuery
            | 'WriteToBigQuery' >> beam.io.WriteToBigQuery(
                'project:dataset.events_stream',
                schema='event_id:STRING,timestamp:TIMESTAMP,data:JSON',
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED
            )
        )

if __name__ == '__main__':
    run_streaming_pipeline()
```

#### Key Differences: Batch vs Stream

| Aspect | Batch | Stream |
|--------|-------|--------|
| **Input** | Bounded | Unbounded |
| **Processing** | One-time | Continuous |
| **Latency** | Higher | Lower |
| **Windowing** | Not needed | Required |
| **Example** | Historical data | Real-time events |

---

### 4.4 Windowing Strategies

#### Fixed Windows

```python
# Process data in 60-second chunks
pipeline | beam.WindowInto(beam.window.FixedWindows(60))

# Aggregation in each window
| 'FixedWindowedCount' >> beam.combiners.Count.Globally()
```

**Use case:** Regular interval metrics (hourly sales, 5-minute stats)

#### Sliding Windows

```python
# 60-second windows, sliding every 30 seconds
pipeline | beam.WindowInto(
    beam.window.SlidingWindows(
        size=60,
        period=30
    )
)
```

**Use case:** Overlapping aggregations (moving averages)

#### Session Windows

```python
# Group events with 30-minute gaps as sessions
pipeline | beam.WindowInto(
    beam.window.Sessions(gap_size=1800)  # 30 minutes in seconds
)
```

**Use case:** User sessions, activity patterns

#### Example: Real-time Traffic Analysis

```python
def run_traffic_analysis():
    options = PipelineOptions()
    options.view_as(StandardOptions).streaming = True

    with beam.Pipeline(options=options) as p:
        (p
         | 'ReadEvents' >> beam.io.ReadFromPubSub(topic='traffic-events')
         | 'ParseJSON' >> beam.Map(lambda x: json.loads(x))
         # 5-minute fixed windows
         | 'Window' >> beam.WindowInto(beam.window.FixedWindows(300))
         # Count events per road
         | 'GroupByRoad' >> beam.Map(lambda event: (event['road_id'], 1))
         | 'Count' >> beam.CombinePerKey(sum)
         # Format and write
         | 'FormatOutput' >> beam.Map(
             lambda x: {
                 'road_id': x[0],
                 'vehicle_count': x[1],
                 'timestamp': beam.utils.timestamp.Timestamp.now()
             }
         )
         | 'WriteToBQ' >> beam.io.WriteToBigQuery(
             'project:dataset.traffic_metrics',
             schema='road_id:STRING,vehicle_count:INTEGER,timestamp:TIMESTAMP'
         )
        )
```

---

### 4.5 Stateful Processing

#### Stateful ParDo

```python
from apache_beam.transforms.stateful_processing import StatefulParDoFn
from beam.utils.timestamp_utils import Timestamp

class StatefulFn(beam.DoFn):
    """Maintain state across elements."""

    STATE_SPEC = beam.transforms.userstate.BagStateSpec('items', beam.coders.PickleCoder())

    def process(self, element, state=beam.DoFn.StateParam(STATE_SPEC)):
        current_items = list(state.read())
        current_items.append(element)

        # Keep only last 10 items
        if len(current_items) > 10:
            current_items = current_items[-10:]

        state.clear()
        for item in current_items:
            state.add(item)

        yield {
            'element': element,
            'state_size': len(current_items),
            'all_items': current_items
        }

# Usage
pipeline | beam.ParDo(StatefulFn())
```

**Use case:** Deduplication, session aggregation, fraud detection

---

### 4.6 Error Handling & Retries

```python
class RobustTransformFn(beam.DoFn):
    """Handle errors gracefully."""

    def process(self, element):
        try:
            # Risky operation
            result = process_element(element)
            yield result
        except ValueError as e:
            # Log error and continue
            print(f"Error processing {element}: {e}")
            # Optionally write to dead-letter queue
            yield pvalue.TaggedOutput('errors', {
                'element': element,
                'error': str(e)
            })

# Capture errors
results = (
    pipeline
    | 'Process' >> beam.ParDo(RobustTransformFn()).with_outputs(
        'main',
        error_output='errors'
    )
)

results['main'] | 'WriteGood' >> beam.io.WriteToBigQuery(...)
results['errors'] | 'WriteErrors' >> beam.io.WriteToText('gs://bucket/errors/')
```

---

### 4.7 Pipeline Monitoring

#### Logging

```python
import logging

class MonitoredFn(beam.DoFn):
    def process(self, element):
        logging.info(f'Processing element: {element}')
        try:
            result = transform(element)
            logging.debug(f'Result: {result}')
            yield result
        except Exception as e:
            logging.error(f'Failed to process {element}: {e}', exc_info=True)

# View logs in Cloud Logging
# gcloud logging read "resource.type=dataflow_step"
```

#### Metrics

```python
from apache_beam.metrics import Metrics

class CountingFn(beam.DoFn):
    def __init__(self):
        self.counter = Metrics.counter('my-namespace', 'processed-elements')

    def process(self, element):
        self.counter.inc()
        yield element

# View metrics in Dataflow console
```

---

### 4.8 Hands-on Lab: Build Complete Pipeline

#### Lab Exercise: E-Commerce Order Processing

**Scenario:** Build a pipeline to process orders, calculate metrics, and update inventory

```python
import apache_beam as beam
import json
from apache_beam.options.pipeline_options import PipelineOptions

class ParseOrderFn(beam.DoFn):
    """Parse order JSON."""
    def process(self, element):
        try:
            order = json.loads(element)
            yield order
        except json.JSONDecodeError as e:
            print(f"Invalid JSON: {element}")

class EnrichOrderFn(beam.DoFn):
    """Add calculated fields."""
    def process(self, order):
        order['total_price'] = order['quantity'] * order['unit_price']
        order['tax'] = order['total_price'] * 0.1
        order['final_price'] = order['total_price'] + order['tax']
        yield order

class FilterHighValueFn(beam.DoFn):
    """Filter orders above $1000."""
    def process(self, order):
        if order['final_price'] > 1000:
            yield order

def run():
    options = PipelineOptions(
        project='your-project',
        runner='DataflowRunner',
        region='us-central1',
        temp_location='gs://your-bucket/temp'
    )

    with beam.Pipeline(options=options) as pipeline:
        (pipeline
         | 'ReadOrders' >> beam.io.ReadFromText('gs://your-bucket/orders/*.jsonl')
         | 'ParseOrder' >> beam.ParDo(ParseOrderFn())
         | 'EnrichOrder' >> beam.ParDo(EnrichOrderFn())
         | 'FilterHighValue' >> beam.ParDo(FilterHighValueFn())
         # Window by 1 hour for metrics
         | 'Window' >> beam.WindowInto(beam.window.FixedWindows(3600))
         # Calculate aggregates
         | 'CountOrders' >> beam.combiners.Count.Globally()
         # Write results
         | 'WriteResults' >> beam.io.WriteToBigQuery(
             'project:dataset.order_metrics',
             schema='order_count:INTEGER,window_start:TIMESTAMP'
         )
        )

if __name__ == '__main__':
    run()
```

**Expected Output:**
- ✅ Orders parsed and enriched
- ✅ High-value orders filtered
- ✅ Hourly metrics calculated
- ✅ Results in BigQuery

---

## 📊 Performance Tips

| Optimization | Benefit | Trade-off |
|---|---|---|
| Increase workers | Faster processing | Higher cost |
| Use batch mode | 10x cheaper | Higher latency |
| Pre-aggregate | Less data shuffled | More memory |
| External shuffle | Handles large data | Slower |

---

## ❓ Quiz

1. What's the main difference between Batch and Stream processing?
   - A) Language used
   - B) **Bounded vs Unbounded data** ✅
   - C) Cloud provider
   - D) Cost model

2. Which windowing strategy groups consecutive events?
   - A) Fixed
   - B) Sliding
   - **C) Session** ✅
   - D) All

3. How do you handle errors in Dataflow?
   - A) Try-catch blocks
   - B) TaggedOutput
   - C) Dead letter queues
   - **D) All of the above** ✅

---

## 📚 Additional Resources

- [Apache Beam Programming Guide](https://beam.apache.org/documentation/programming-guide/)
- [Dataflow Templates](https://cloud.google.com/dataflow/docs/guides/templates/provided-templates)
- [Dataflow Best Practices](https://cloud.google.com/dataflow/docs/concepts/best-practices)

---

## ✅ Summary

- Apache Beam provides unified batch/stream model
- Use Dataflow for serverless execution
- Apply appropriate windowing strategies
- Handle errors and monitor pipelines
- Optimize for cost and performance

**Next Module:** Dataproc & Spark Integration
