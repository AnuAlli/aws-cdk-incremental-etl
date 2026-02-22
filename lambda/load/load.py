"""
Load Lambda Function
Loads processed data to analytics-ready destinations
Supports multiple output formats and destinations
"""

import json
import boto3
import os
from typing import Dict, Any, List
from datetime import datetime

PROCESSED_BUCKET = os.environ.get("PROCESSED_BUCKET", "")

s3_client = boto3.client("s3")


def convert_to_parquet_format(records: List[Dict]) -> bytes:
    """
    Convert JSON records to Parquet format
    
    Parquet provides:
    - Columnar storage (better for analytics)
    - Built-in compression
    - Schema evolution support
    """
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
        
        # Convert to PyArrow table
        table = pa.Table.from_pylist(records)
        
        # Write to Parquet bytes
        buffer = pa.BufferOutputStream()
        pq.write_table(table, buffer)
        return buffer.getvalue().to_pybytes()
        
    except ImportError:
        # Fallback: return as formatted JSON
        return json.dumps(records).encode()


def convert_to_analytics_format(records: List[Dict]) -> Dict[str, Any]:
    """
    Convert to analytics-ready format
    
    Creates:
    - Summary statistics
    - Aggregated metrics
    - Dimension tables
    """
    if not records:
        return {"summary": {"total_records": 0}}
    
    # Calculate summary stats
    sources = {}
    for record in records:
        source = record.get("data_source", "unknown")
        sources[source] = sources.get(source, 0) + 1
    
    # Build analytics output
    analytics = {
        "summary": {
            "total_records": len(records),
            "processing_timestamp": datetime.utcnow().isoformat(),
            "sources": sources
        },
        "records": records
    }
    
    return analytics


def load_to_snowflake_format(records: List[Dict]) -> Dict[str, Any]:
    """
    Format data for Snowflake loading
    
    Creates:
    - COPY INTO compatible format
    - Stage file preparation
    - Metadata for loading
    """
    # Flatten nested structures for Snowflake
    flattened = []
    for record in records:
        flat_record = {
            "record_id": record.get("record_id"),
            "ingestion_time": record.get("ingestion_time"),
            "processed_time": record.get("processed_time"),
            "data_source": record.get("data_source"),
            "payload_json": json.dumps(record.get("payload", {})),
            "record_hash": record.get("record_hash"),
        }
        flattened.append(flat_record)
    
    return {
        "format_version": "1.0",
        "target": "snowflake",
        "schema": {
            "columns": [
                {"name": "RECORD_ID", "type": "VARCHAR"},
                {"name": "INGESTION_TIME", "type": "TIMESTAMP"},
                {"name": "PROCESSED_TIME", "type": "TIMESTAMP"},
                {"name": "DATA_SOURCE", "type": "VARCHAR"},
                {"name": "PAYLOAD_JSON", "type": "VARIANT"},
                {"name": "RECORD_HASH", "type": "VARCHAR"},
            ]
        },
        "records": flattened,
        "copy_command_template": """
COPY INTO target_table
FROM @stage/path
FILES = ('{filename}')
FILE_FORMAT = (TYPE = 'JSON')
"""
    }


def handler(event, context):
    """
    Main load Lambda handler
    
    Converts processed data to analytics-ready formats
    """
    print("Starting load lambda...")
    print(f"Event: {json.dumps(event)}")
    
    # Handle S3 triggers or direct invocation
    if "Records" in event and "s3" in event["Records"][0]:
        s3_records = event["Records"]
    else:
        # Demo mode
        s3_records = [{"s3": {"bucket": {"name": PROCESSED_BUCKET}, 
                              "object": {"key": "demo/processed.json"}}}]
    
    results = []
    
    for s3_record in s3_records:
        bucket = s3_record["s3"]["bucket"]["name"]
        key = s3_record["s3"]["object"]["key"]
        
        print(f"Loading: {bucket}/{key}")
        
        # Read processed data
        try:
            response = s3_client.get_object(Bucket=bucket, Key=key)
            data = json.loads(response["Body"].read().decode())
        except Exception as e:
            print(f"Error reading: {e}")
            continue
        
        # Handle both single file and list of records
        if isinstance(data, dict) and "records" in data:
            records = data["records"]
        elif isinstance(data, list):
            records = data
        else:
            records = [data]
        
        # Convert to multiple formats
        outputs = {}
        
        # 1. Analytics-ready JSON
        analytics_data = convert_to_analytics_format(records)
        analytics_key = key.replace(".json", "_analytics.json")
        s3_client.put_object(
            Bucket=bucket,
            Key=analytics_key,
            Body=json.dumps(analytics_data, indent=2),
            ContentType="application/json"
        )
        outputs["analytics"] = analytics_key
        
        # 2. Snowflake format (for production integration)
        snowflake_data = load_to_snowflake_format(records)
        snowflake_key = key.replace(".json", "_snowflake.json")
        s3_client.put_object(
            Bucket=bucket,
            Key=snowflake_key,
            Body=json.dumps(snowflake_data, indent=2),
            ContentType="application/json"
        )
        outputs["snowflake"] = snowflake_key
        
        # 3. Parquet (if pyarrow available)
        try:
            parquet_data = convert_to_parquet_format(records)
            parquet_key = key.replace(".json", ".parquet")
            s3_client.put_object(
                Bucket=bucket,
                Key=parquet_key,
                Body=parquet_data,
                ContentType="application/octet-stream"
            )
            outputs["parquet"] = parquet_key
        except Exception as e:
            print(f"Parquet conversion skipped: {e}")
        
        results.append({
            "input_key": key,
            "records_loaded": len(records),
            "outputs": outputs
        })
        
        print(f"Loaded {len(records)} records, outputs: {outputs}")
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Load complete",
            "results": results
        })
    }


# ============================================
# LOAD PATTERNS EXPLAINED
# ============================================
"""
This load function demonstrates analytics loading patterns:

1. MULTIPLE OUTPUT FORMATS:
   - JSON for flexibility
   - Parquet for performance
   - Format-specific (Snowflake, BigQuery, etc.)

2. SCHEMA MANAGEMENT:
   - Define target schemas
   - Generate COPY commands
   - Handle nested data

3. PARTITIONING:
   - Organize by date/source
   - Optimize for query patterns
   - Enable efficient scans

4. DATA LINEAGE:
   - Track source to target
   - Record processing timestamps
   - Maintain audit trail

5. NEAR REAL-TIME:
   - Lambda can process per-batch
   - Combine with Kinesis for streaming
   - Snowpipe for automatic loading
"""
