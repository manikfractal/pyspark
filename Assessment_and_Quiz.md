# GCP L1 Training - Assessment & Quiz
**Knowledge check and evaluation materials**

---

## 📋 Assessment Overview

| Component | Weight | Format |
|-----------|--------|--------|
| Module Quizzes | 20% | Multiple choice & short answer |
| Hands-on Labs | 40% | Practical implementation |
| Capstone Project | 30% | End-to-end solution |
| Participation | 10% | Engagement & questions |

**Passing Score:** 70% overall

---

## 🧪 Module 1: Fundamentals Quiz

### Multiple Choice (1 point each)

**1.** Which GCP service would you use for real-time messaging between microservices?
- A) Cloud Storage
- B) BigQuery
- C) **Cloud Pub/Sub** ✅
- D) Dataproc

**2.** What is the primary billing model for BigQuery?
- A) Per hour of compute
- B) **Per TB of data scanned** ✅
- C) Per GB stored
- D) Per query executed

**3.** Which service is best for storing unstructured files like images and logs?
- A) BigQuery
- B) Cloud SQL
- C) **Cloud Storage** ✅
- D) Dataflow

**4.** What does the medallion architecture consist of?
- A) Bronze and Silver only
- B) **Bronze, Silver, and Gold** ✅
- C) Gold and Platinum
- D) Raw and Processed

**5.** Which service provides serverless batch and stream processing?
- A) Dataproc
- B) Cloud Functions
- C) **Dataflow** ✅
- D) Cloud Scheduler

### Short Answer (2 points each)

**6.** Explain the difference between Cloud Storage and BigQuery in 2-3 sentences.

**Answer:** Cloud Storage is for storing unstructured data (files, blobs) and charges per GB stored. BigQuery is a data warehouse for structured data analysis and charges per TB scanned. Cloud Storage is ideal for raw data; BigQuery is for analytics.

**7.** When would you use Dataproc instead of Dataflow?

**Answer:** Use Dataproc when you need Hadoop/Spark ecosystem tools, existing Spark/Hadoop code, or more control over cluster configuration. Use Dataflow for simpler Apache Beam pipelines or when you want fully managed serverless processing.

---

## 🧪 Module 3: BigQuery Quiz

### Multiple Choice (1 point each)

**1.** What is the benefit of partitioning a BigQuery table?
- A) Reduces storage cost
- B) **Reduces query cost and improves performance** ✅
- C) Increases data accuracy
- D) Enables real-time queries

**2.** How do you access a nested STRUCT field in BigQuery SQL?
- A) `properties['device.type']`
- B) `properties.device['type']`
- C) **`properties.device.type`** ✅
- D) `properties->device->type`

**3.** What does UNNEST do in BigQuery?
- A) Removes NULL values
- B) **Expands arrays into rows** ✅
- C) Compresses data
- D) Joins tables

**4.** When would you use clustering instead of partitioning?
- A) When you have time-series data
- B) **When you filter by specific column values** ✅
- C) When you need to reduce costs
- D) When you have large tables

**5.** What is an approximate query in BigQuery useful for?
- A) When you don't need exact results
- B) **For faster results with acceptable accuracy trade-off** ✅
- C) When data quality is poor
- D) For testing purposes only

### Short Answer (2 points each)

**6.** Write a query to find the top 3 countries by customer count.

```sql
SELECT
  country,
  COUNT(*) as customer_count
FROM customers
GROUP BY country
ORDER BY customer_count DESC
LIMIT 3;
```

**7.** Explain the difference between a view and a materialized view in BigQuery.

**Answer:** A view is a logical table that runs the query each time it's accessed. A materialized view stores the query results and updates them periodically, making queries faster but using storage space.

---

## 🧪 Module 4: Dataflow Quiz

### Multiple Choice (1 point each)

**1.** What is Apache Beam primarily used for?
- A) Machine learning
- B) **Unified batch and stream processing** ✅
- C) Data visualization
- D) Database management

**2.** What is a PCollection in Apache Beam?
- A) A project collection
- B) **An immutable distributed dataset** ✅
- C) A pipeline component
- D) A data format

**3.** When processing streaming data, why is windowing necessary?
- A) To reduce costs
- B) **To aggregate unbounded data into finite chunks** ✅
- C) To improve accuracy
- D) To simplify code

**4.** Which windowing strategy groups events with inactivity gaps?
- A) Fixed Windows
- B) Sliding Windows
- C) **Session Windows** ✅
- D) Tumbling Windows

**5.** What does stateful processing allow you to do?
- A) Run multiple pipelines
- B) **Maintain state across element processing** ✅
- C) Speed up queries
- D) Reduce memory usage

### Short Answer (2 points each)

**6.** Write a simple Apache Beam transform that converts strings to uppercase.

```python
import apache_beam as beam

class UppercaseFn(beam.DoFn):
    def process(self, element):
        yield element.upper()

pipeline | beam.ParDo(UppercaseFn())
```

**7.** Explain the difference between batch and stream processing in Dataflow.

**Answer:** Batch processing handles bounded data with one-time execution and higher latency. Stream processing handles unbounded data continuously with lower latency and requires windowing.

---

## 🧪 Module 7: Data Lake Architecture Quiz

### Multiple Choice (1 point each)

**1.** What is the purpose of the Bronze layer in medallion architecture?
- A) Analytics-ready data
- B) **Raw, unprocessed data** ✅
- C) Cleaned data
- D) Aggregated metrics

**2.** Which layer should have data quality checks?
- A) Bronze → Silver
- B) Silver → Gold
- C) **Both Bronze→Silver and Silver→Gold** ✅
- D) Only Gold

**3.** What is data governance in a data lake?
- A) Storing data securely
- B) **Controlling access and metadata** ✅
- C) Processing data
- D) Backing up data

**4.** When should you create a data lake vs data warehouse?
- A) Always create both
- B) Data lake for structured, data warehouse for unstructured
- C) **Data lake for variety/volume, warehouse for analytics** ✅
- D) Never create a data lake

### Short Answer (2 points each)

**5.** Design a data lake architecture for an IoT company collecting sensor data.

**Answer:**
- Bronze: Raw sensor readings in Cloud Storage (partitioned by device_id/date)
- Silver: Cleaned readings with validation, outlier detection removed
- Gold: Aggregated metrics (hourly averages by sensor) in BigQuery

**6.** What metadata would you track in a data lake?

**Answer:** Data owner, creation date, last modified, format, schema, quality metrics, lineage, access permissions, SLA requirements.

---

## 💻 Hands-on Lab Assessment

### Evaluation Criteria

**Lab 1-3: Basic Tasks (30 points)**
- ✅ Task completion (10 pts)
- ✅ Correct output (10 pts)
- ✅ Following best practices (10 pts)

**Lab 4-6: Complex Tasks (40 points)**
- ✅ Task completion (10 pts)
- ✅ Code quality (10 pts)
- ✅ Error handling (10 pts)
- ✅ Documentation (10 pts)

**Lab 7-10: Advanced Tasks (30 points)**
- ✅ Architecture design (10 pts)
- ✅ Implementation (10 pts)
- ✅ Optimization (10 pts)

**Total Lab Score: 100 points = 40% of final grade**

### Lab Submission Checklist

For each lab, submit:
- [ ] Working code/solution
- [ ] README with instructions
- [ ] Screenshots of output
- [ ] Any configuration files
- [ ] Answers to questions

---

## 🎓 Capstone Project Assessment

### Rubric (30% of final grade)

#### Architecture & Design (8 points)
- [ ] Appropriate service selection (2 pts)
- [ ] Clear architecture diagram (2 pts)
- [ ] Design decisions documented (2 pts)
- [ ] Scalability considered (2 pts)

#### Implementation (10 points)
- [ ] All requirements met (3 pts)
- [ ] Code quality and organization (3 pts)
- [ ] Error handling and logging (2 pts)
- [ ] Testing and validation (2 pts)

#### Analytics & Insights (8 points)
- [ ] Correct analysis queries (3 pts)
- [ ] Meaningful visualizations (3 pts)
- [ ] Business insights identified (2 pts)

#### Documentation & Presentation (4 points)
- [ ] Code documentation (1 pt)
- [ ] Architecture documentation (1 pt)
- [ ] Presentation clarity (1 pt)
- [ ] Live demo successful (1 pt)

**Total: 30 points**

---

## 📊 Final Exam Sample Questions

### Section 1: Conceptual (20 questions, 1 point each)

**1.** Which of the following is NOT a Google Cloud storage service?
- A) Bigtable
- B) Cloud Storage
- C) **Amazon S3** ✅ (Correct: This is AWS)
- D) Cloud SQL

**2.** What is the main advantage of using BigQuery Slots?
- A) Lower storage costs
- B) **Predictable, consistent performance** ✅
- C) Faster data loading
- D) Better data quality

**3.** In Apache Beam, what does the runner do?
- A) Defines the pipeline logic
- B) **Executes the pipeline** ✅
- C) Stores the data
- D) Visualizes results

**4.** What's the purpose of a dead-letter queue in Dataflow?
- A) To delete failed messages
- B) **To capture messages that failed processing** ✅
- C) To store old messages
- D) To reduce processing time

**5.** Which is true about Cloud Pub/Sub messages?
- A) Guaranteed once delivery
- B) **At-least-once delivery** ✅
- C) No guarantees
- D) Exactly-once only

**[15 more similar questions...]**

### Section 2: Practical Scenarios (10 questions, 2 points each)

**1.** You have a 1TB BigQuery table that's scanned daily for a specific date. It takes 60 seconds. What optimization would help most?
- A) Add more rows
- B) **Partition by date** ✅
- C) Use more columns
- D) Increase cluster size

**Expected Answer:** Partitioning would reduce the scanned data to just 1 day's worth (~3GB), cutting costs by 99% and improving speed significantly.

**2.** A Dataflow pipeline processes 1M events/hour. 10% fail processing. What should you implement?
- A) Ignore failures
- B) **Dead-letter queue with retry logic** ✅
- C) Stop the pipeline
- D) Log and continue

**Expected Answer:** Implement a dead-letter queue to capture failed events, retry with exponential backoff, and alert on high failure rates.

**[8 more scenario-based questions...]**

---

## 🎯 Knowledge Level Assessment

### Entry Assessment
- Completed Module 1 quiz: 80%+ → Ready for Module 2
- Completed Lab 1: Working → Ready to continue

### Mid-point Assessment (After Module 5)
- Module quizzes average: 75%+
- Labs 1-5 completed
- Can explain: BigQuery schema design, Dataflow basics

### Final Assessment
- Module quizzes average: 80%+
- All labs completed
- Capstone project completed
- Can design end-to-end solution

---

## 📈 Performance Tracking

### Weekly Progress

```
Week 1:
  ✅ Fundamentals quiz: 85%
  ✅ Lab 1: Passed
  ✅ Lab 2: Passed

Week 2:
  ✅ BigQuery quiz: 90%
  ✅ Lab 3: Passed
  ✅ Lab 4: Passed

Week 3:
  ✅ Dataflow quiz: 78%
  ✅ Lab 5: Passed
  ✅ Lab 6: Passed

Week 4:
  ✅ Architecture quiz: 88%
  ✅ Capstone: In progress

Overall: 87% (Excellent)
```

---

## 🎓 Certification Criteria

### To Earn GCP L1 Data Services Certification

- [ ] Minimum 70% on final exam
- [ ] All 10 labs completed successfully
- [ ] Capstone project score ≥ 70%
- [ ] Attendance ≥ 80%
- [ ] Code quality standards met

### Certificate Includes

- Your name and achievement
- Date of completion
- Skills validated:
  - Cloud Storage fundamentals
  - BigQuery analytics
  - Dataflow pipelines
  - Data architecture design
  - Real-world project delivery

---

## 📚 Study Tips

### For Quizzes
1. Review module content before quiz
2. Take practice quizzes
3. Focus on WHY, not just WHAT
4. Understand trade-offs

### For Labs
1. Follow instructions carefully
2. Understand each step
3. Troubleshoot errors systematically
4. Document your process
5. Compare with sample solutions

### For Capstone
1. Start planning early
2. Break into smaller tasks
3. Test incrementally
4. Get feedback regularly
5. Document thoroughly

### Study Schedule

```
Week 1: Modules 1-2, Labs 1-2, Quiz 1
Week 2: Modules 3-4, Labs 3-5, Quiz 2
Week 3: Modules 5-7, Labs 6-8, Quiz 3
Week 4: Modules 8-10, Labs 9-10, Quiz 4
Week 5: Capstone project work
Week 6: Capstone presentations & final exam
```

---

## ❓ FAQ - Assessment Questions

**Q: What if I fail a quiz?**
A: You can retake it. Focus on the topics you struggled with.

**Q: Can I retake labs?**
A: Yes, you can redo labs to improve your score.

**Q: What's the passing score for capstone?**
A: 70% (needs all major components completed).

**Q: How is final grade calculated?**
A: 20% quizzes + 40% labs + 30% capstone + 10% participation

**Q: Is there a time limit for labs?**
A: Labs should be completed within 2 weeks of the module.

**Q: Can I work in teams on labs?**
A: Labs 1-8 are individual. Capstone can be 1-3 people.

---

## 📝 Self-Assessment Checklist

Rate yourself 1-5 (1=beginner, 5=expert):

**Conceptual Understanding**
- [ ] GCP services (___/5)
- [ ] Data architecture (___/5)
- [ ] Cloud concepts (___/5)

**Practical Skills**
- [ ] SQL & queries (___/5)
- [ ] Pipeline development (___/5)
- [ ] Cloud CLI tools (___/5)

**Problem Solving**
- [ ] Troubleshooting (___/5)
- [ ] Design thinking (___/5)
- [ ] Optimization (___/5)

**Average Score: ___/5**

---

## 🎓 Next Steps After Training

1. **Certifications**
   - Google Cloud Associate Cloud Engineer
   - Google Cloud Professional Data Engineer

2. **Advanced Topics**
   - Vertex AI & ML pipelines
   - Advanced analytics
   - Real-time streaming

3. **Projects**
   - Build real-world solutions
   - Contribute to open source
   - Share knowledge with others

4. **Community**
   - Join GCP user groups
   - Attend meetups
   - Follow GCP blog

---

**Good luck with your assessment!** 📚✨
