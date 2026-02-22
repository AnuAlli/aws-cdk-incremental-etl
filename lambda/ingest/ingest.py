"""
Ingestion Lambda Function
Fetches data from external APIs and stores in S3 raw bucket
Tracks watermark for incremental processing
"""

import json
import boto3
import os
import datetime
import hashlib
from typing import Dict, Any, Optional

# Environment variables
RAW_BUCKET = os.environ.get("RAW_BUCKET", "")
WATERMARK_TABLE = os.environ.get("WATERMARK_TABLE", "")

s3_client = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")
watermark_table = dynamodb.Table(WATERMARK_TABLE)


def get_watermark(pipeline_id: str, source_name: str) -> Optional[str]:
    """Get the last watermark for incremental processing"""
    try:
        response = watermark_table.get_item(
            Key={
                "pipeline_id": pipeline_id,
                "source_name": source_name
            }
        )
        return response.get("Item", {}).get("last_watermark")
    except Exception as e:
        print(f"Error getting watermark: {e}")
        return None


def save_watermark(pipeline_id: str, source_name: str, watermark: str):
    """Save watermark for incremental processing"""
    try:
        watermark_table.put_item(
            Item={
                "pipeline_id": pipeline_id,
                "source_name": source_name,
                "last_watermark": watermark,
                "updated_at": datetime.datetime.utcnow().isoformat()
            }
        )
    except Exception as e:
        print(f"Error saving watermark: {e}")


def fetch_from_api(source_config: Dict[str, Any], watermark: Optional[str]) -> list:
    """
    Fetch data from API using incremental pattern
    
    Args:
        source_config: Configuration for the data source
        watermark: Last processed timestamp/ID for incremental fetch
    
    Returns:
        List of records fetched
    """
    # This is a demo - in production, replace with actual API calls
    # Examples: REST APIs, GraphQL, database CDC, streaming, etc.
    
    api_url = source_config.get("url")
    auth_type = source_config.get("auth_type", "none")
    
    # Demo data for illustration
    demo_records = [
        {
            "id": str(hashlib.md5(f"{watermark}_{i}".encode()).hexdigest()),
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "source": source_config.get("name"),
            "data": {
                "record_type": "demo",
                "sequence": i,
                "payload": f"Sample data record {i}"
            }
        }
        for i in range(10)
    ]
    
    return demo_records


def handler(event, context):
    """
    Main Lambda handler for ingestion
    
    Supports both scheduled triggers and manual invocations
    """
    print("Starting ingestion lambda...")
    print(f"Event: {json.dumps(event)}")
    
    # Pipeline configuration - in production, load from parameter store/secrets
    pipelines = [
        {
            "pipeline_id": "job-data-pipeline",
            "source_name": "upwork-api",
            "url": "https://api.upwork.com/v2/jobs",
            "auth_type": "api_key",
            "watermark_field": "posted_time"
        },
        {
            "pipeline_id": "job-data-pipeline", 
            "source_name": "linkedin-jobs",
            "url": "https://api.linkedin.com/v2/jobs",
            "auth_type": "oauth",
            "watermark_field": "created_time"
        }
    ]
    
    results = []
    
    for pipeline in pipelines:
        pipeline_id = pipeline["pipeline_id"]
        source_name = pipeline["source_name"]
        
        print(f"Processing source: {source_name}")
        
        # Get watermark for incremental processing
        watermark = get_watermark(pipeline_id, source_name)
        print(f"Current watermark: {watermark}")
        
        # Fetch data from API (incremental if watermark exists)
        records = fetch_from_api(pipeline, watermark)
        
        if records:
            # Generate unique batch ID
            batch_id = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            
            # Determine new watermark (max timestamp/ID from fetched data)
            new_watermark = records[-1].get("timestamp")
            
            # Save raw data to S3
            raw_key = f"{source_name}/{batch_id}_records.json"
            s3_client.put_object(
                Bucket=RAW_BUCKET,
                Key=raw_key,
                Body=json.dumps(records, indent=2),
                ContentType="application/json"
            )
            
            # Update watermark
            save_watermark(pipeline_id, source_name, new_watermark)
            
            results.append({
                "source": source_name,
                "records_fetched": len(records),
                "batch_id": batch_id,
                "raw_key": raw_key,
                "watermark": new_watermark
            })
            
            print(f"Ingested {len(records)} records from {source_name}")
        else:
            print(f"No new records from {source_name}")
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Ingestion complete",
            "results": results
        })
    }


# ============================================
# INCREMENTAL PATTERN EXPLANATION
# ============================================
"""
This ingestion function demonstrates the incremental ETL pattern:

1. WATERMARK TRACKING:
   - Stores last processed timestamp/ID in DynamoDB
   - Used to fetch only new data since last run

2. IDEMPOTENCY:
   - Each batch has unique ID (timestamp-based)
   - Can reprocess by using same watermark

3. FAULT TOLERANCE:
   - Watermark updated AFTER successful S3 write
   - On failure, next run picks up from last good watermark

4. SCALABILITY:
   - Lambda scales automatically
   - Can parallelize multiple source ingestion
   - S3 can handle unlimited data volume

5. MONITORING:
   - CloudWatch logs for each run
   - Track records fetched per source
   - Alert on prolonged no-data or errors
"""
