# Incremental ETL Pipeline with AWS CDK

A production-style data engineering demo showcasing incremental ETL patterns using AWS CDK, Lambda, S3, and DynamoDB.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌───────────────────┐
│  External APIs  │────▶│  Ingest Lambda   │────▶│   S3 Raw Bucket   │
│  (Upwork, etc) │     │  (Poll & Fetch)  │     │   (JSON files)    │
└─────────────────┘     └──────────────────┘     └─────────┬─────────┘
                                                            │
                                                            ▼
┌─────────────────┐     ┌──────────────────┐     ┌───────────────────┐
│ Analytics/      │◀────│  Load Lambda     │◀────│  Transform Lambda │
│ Snowflake      │     │ (Format & Load)  │     │  (Clean & Enrich) │
└─────────────────┘     └──────────────────┘     └─────────┬─────────┘
                                                           │
                                                           ▼
                                                  ┌───────────────────┐
                                                  │ S3 Processed Bucket│
                                                  │ (JSON/Parquet)    │
                                                  └───────────────────┘
```

## Components

### Infrastructure (AWS CDK)
- **S3 Buckets**: Raw data, processed data, scripts
- **Lambda Functions**: Ingest, Transform, Load
- **DynamoDB**: Watermark/state tracking table
- **CloudWatch Events**: Hourly ETL schedule
- **IAM**: Fine-grained permissions

### Lambda Functions
1. **Ingest**: Fetches from APIs, tracks watermarks
2. **Transform**: Cleans, validates, enriches data
3. **Load**: Converts to analytics formats (JSON, Parquet, Snowflake)

## Prerequisites

```bash
# Install AWS CDK
npm install -g aws-cdk

# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Deployment

```bash
# Update app.py with your AWS account/region
# Edit app.py and replace:
#   account="123456789012"  -> your AWS account
#   region="us-east-1"      -> your preferred region

# Bootstrap CDK (first time only)
cdk bootstrap

# Deploy stack
cdk deploy

# View outputs
# - RawDataBucket: S3 bucket for incoming data
# - ProcessedDataBucket: S3 bucket for transformed data  
# - WatermarkTable: DynamoDB for state tracking
```

## How It Works

### Incremental Pattern

1. **Watermark Tracking**: DynamoDB stores last processed timestamp per source
2. **Incremental Fetch**: Each run fetches only new data since last watermark
3. **Idempotent**: Can reprocess by resetting watermark
4. **Fault Tolerant**: Watermark updates after successful S3 write

### ETL Flow

1. **Ingest** (every hour via CloudWatch)
   - Poll APIs with watermark
   - Save raw JSON to S3
   - Update watermark

2. **Transform** (triggered by S3)
   - Read raw data
   - Apply business logic
   - Validate and clean

3. **Load** (triggered by S3)
   - Convert to analytics formats
   - Parquet for performance
   - Snowflake-ready format

## Testing Locally

```bash
# Test Ingest Lambda
python -c "
import json
from lambda_ingest.ingest import handler
result = handler({}, None)
print(json.dumps(result, indent=2))
"

# Test Transform Lambda
python -c "
import json
from lambda_transform.transform import handler
event = {'Records': [{'s3': {'bucket': {'name': 'test'}, 'object': {'key': 'test.json'}}}]}
result = handler(event, None)
print(json.dumps(result, indent=2))
"
```

## Monitoring

### CloudWatch Logs
- `/aws/lambda/ingest-*` - Ingestion logs
- `/aws/lambda/transform-*` - Transformation logs
- `/aws/lambda/load-*` - Loading logs

### Metrics to Track
- Records fetched per run
- Processing duration
- Error rates
- Data quality metrics

## Extending This Project

### Add New Data Sources
```python
# In ingest Lambda, add to pipelines list:
{
    "pipeline_id": "new-source",
    "source_name": "new-api",
    "url": "https://api.newsource.com/data",
    "auth_type": "oauth",
    "watermark_field": "created_at"
}
```

### Add Snowflake Loading
```python
# In load Lambda, add:
from snowflake import connector

def load_to_snowflake(records, table_name):
    conn = connector.connect(...)
    conn.cursor().copy_into(table_name, records)
```

### Add Streaming (Kinesis)
```python
# Replace CloudWatch with Kinesis trigger
from aws_cdk import aws_kinesis as kinesis

stream = kinesis.Stream(self, "ETLStream")
```

## Use Cases This Demonstrates

- ✅ API → S3 → Analytics pipelines
- ✅ Incremental/CDC data loading
- ✅ Infrastructure as Code with CDK
- ✅ Serverless ETL (Lambda)
- ✅ Data quality validation
- ✅ Multi-format output (JSON, Parquet)
- ✅ Cloud-native monitoring

## Cost Notes

- **S3**: ~$0.023/GB/month (standard)
- **Lambda**: Free tier covers ~1M requests
- **DynamoDB**: ~$0.25/GB/month (on-demand)
- **CloudWatch**: Free tier covers basic monitoring

## Cleanup

```bash
cdk destroy
```

---

**Perfect for**: Upwork proposals, freelance demos, architecture discussions about modern ETL patterns on AWS.
