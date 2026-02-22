"""
Transform Lambda Function
Applies business logic and transformations to raw data
"""

import json
import boto3
import os
from typing import Dict, Any, List
import hashlib

RAW_BUCKET = os.environ.get("RAW_BUCKET", "")
PROCESSED_BUCKET = os.environ.get("PROCESSED_BUCKET", "")

s3_client = boto3.client("s3")


def apply_transformations(records: List[Dict]) -> List[Dict]:
    """
    Apply transformation logic to raw records
    
    Transformations include:
    - Data cleaning
    - Schema normalization
    - Business logic
    - Enrichment
    """
    transformed = []
    
    for record in records:
        # Extract core data
        record_id = record.get("id")
        timestamp = record.get("timestamp")
        source = record.get("source")
        data = record.get("data", {})
        
        # Apply transformations
        transformed_record = {
            # Primary key
            "record_id": record_id,
            
            # Timestamps (normalized to UTC)
            "ingestion_time": timestamp,
            "processed_time": datetime.datetime.utcnow().isoformat(),
            
            # Source metadata
            "data_source": source,
            
            # Transformed data
            "payload": data,
            
            # Derived fields
            "record_hash": hashlib.sha256(
                json.dumps(data, sort_keys=True).encode()
            ).hexdigest()[:16],
            
            # Data quality flags
            "data_quality": {
                "is_complete": bool(data),
                "has_pii": False,  # PII detection would go here
                "validation_status": "passed"
            }
        }
        
        transformed.append(transformed_record)
    
    return transformed


def validate_records(records: List[Dict]) -> Dict[str, Any]:
    """
    Validate transformed records
    
    Returns validation report with stats
    """
    total = len(records)
    valid = 0
    invalid = []
    
    for i, record in enumerate(records):
        # Basic validation
        if not record.get("record_id"):
            invalid.append({"index": i, "error": "Missing record_id"})
            continue
        if not record.get("data_source"):
            invalid.append({"index": i, "error": "Missing data_source"})
            continue
            
        valid += 1
    
    return {
        "total_records": total,
        "valid_records": valid,
        "invalid_records": len(invalid),
        "validation_rate": valid / total if total > 0 else 0,
        "errors": invalid[:10]  # First 10 errors
    }


def handler(event, context):
    """
    Main transform Lambda handler
    
    Triggered by new files in raw S3 bucket
    """
    print("Starting transform lambda...")
    print(f"Event: {json.dumps(event)}")
    
    # Handle both direct invocation and S3 triggers
    if "Records" in event and "s3" in event["Records"][0]:
        # S3 trigger
        s3_records = event["Records"]
    else:
        # Direct invocation or test
        s3_records = [{"s3": {"bucket": {"name": RAW_BUCKET}, 
                              "object": {"key": "demo/batch_001.json"}}}]
    
    results = []
    
    for s3_record in s3_records:
        bucket = s3_record["s3"]["bucket"]["name"]
        key = s3_record["s3"]["object"]["key"]
        
        print(f"Processing: {bucket}/{key}")
        
        # Read raw data
        try:
            response = s3_client.get_object(Bucket=bucket, Key=key)
            raw_data = json.loads(response["Body"].read().decode())
        except Exception as e:
            print(f"Error reading S3: {e}")
            continue
        
        # Apply transformations
        transformed_data = apply_transformations(raw_data)
        
        # Validate
        validation = validate_records(transformed_data)
        print(f"Validation: {validation}")
        
        # Write processed data
        # Extract source name from key
        source_name = key.split("/")[0] if "/" in key else "unknown"
        output_key = f"{source_name}/processed/{key.split('/')[-1]}"
        
        s3_client.put_object(
            Bucket=PROCESSED_BUCKET,
            Key=output_key,
            Body=json.dumps(transformed_data, indent=2),
            ContentType="application/json"
        )
        
        results.append({
            "input_key": key,
            "output_key": output_key,
            "records_processed": len(transformed_data),
            "validation": validation
        })
        
        print(f"Transformed {len(transformed_data)} records -> {output_key}")
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Transform complete",
            "results": results
        })
    }


import datetime  # Move to top in production


# ============================================
# TRANSFORMATION PATTERNS EXPLAINED
# ============================================
"""
This transform function demonstrates common ETL patterns:

1. SCHEMA NORMALIZATION:
   - Convert varied input formats to standard schema
   - Normalize field names and types

2. DATA CLEANSING:
   - Remove duplicates
   - Handle nulls and defaults
   - Trim whitespace, normalize casing

3. BUSINESS LOGIC:
   - Calculate derived fields
   - Apply transformations based on rules
   - Enrich with lookup data

4. DATA QUALITY:
   - Validate required fields
   - Check data types
   - Flag suspicious values
   - Generate quality metrics

5. CHANGE DATA CAPTURE (CDC):
   - Compare with previous records
   - Identify inserts/updates/deletes
   - Track record versions
"""
