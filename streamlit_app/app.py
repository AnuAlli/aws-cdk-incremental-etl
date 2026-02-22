"""
Streamlit Demo App for AWS CDK Incremental ETL Pipeline
Use this to showcase the project to Upwork clients
"""

import streamlit as st
import pandas as pd
import json
import time
from datetime import datetime, timedelta
import random
import uuid

# Page config
st.set_page_config(
    page_title="Incremental ETL Pipeline Demo",
    page_icon="🔄",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF9900;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #FF9900;
    }
    .success-metric {
        border-left-color: #28a745;
    }
    .warning-metric {
        border-left-color: #ffc107;
    }
    .info-metric {
        border-left-color: #17a2b8;
    }
    .code-block {
        background-color: #1e1e1e;
        color: #d4d4d4;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: 'Courier New', monospace;
    }
    .architecture-diagram {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 1rem;
        color: white;
    }
    .step-card {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .step-ingest { border-left: 4px solid #FF9900; }
    .step-transform { border-left: 4px solid #9b59b6; }
    .step-load { border-left: 4px solid #28a745; }
</style>
""", unsafe_allow_html=True)

# Session state for demo
if 'pipeline_run' not in st.session_state:
    st.session_state.pipeline_run = {
        'runs': [],
        'metrics': {
            'total_records': 0,
            'success_rate': 0,
            'last_run': None
        }
    }


def generate_demo_data():
    """Generate demo data for the pipeline"""
    sources = ['Upwork Jobs', 'LinkedIn Jobs', 'Indeed', 'Glassdoor']
    records = []
    
    for i in range(random.randint(50, 200)):
        records.append({
            'id': str(uuid.uuid4())[:8],
            'source': random.choice(sources),
            'title': f"Data Engineer {random.choice(['Jr', 'Sr', 'Lead', 'Manager'])}",
            'company': f"Company {random.randint(1, 100)}",
            'location': random.choice(['Remote', 'Austin, TX', 'New York, NY', 'San Francisco, CA']),
            'salary': f"${random.randint(80, 200)}K",
            'timestamp': datetime.utcnow().isoformat(),
            'skills': ', '.join(random.sample(['Python', 'SQL', 'AWS', 'Snowflake', 'Airflow', 'Spark', 'ETL'], 3))
        })
    
    return records


def run_pipeline_stage(stage_name, records, delay=1):
    """Simulate running a pipeline stage"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i in range(100):
        time.sleep(delay / 100)
        progress_bar.progress(i + 1)
        status_text.text(f"Running {stage_name}... {i+1}%")
    
    progress_bar.empty()
    status_text.empty()
    
    # Return processed records with metadata
    return {
        'stage': stage_name,
        'records_in': len(records),
        'records_out': len(records),
        'success': True,
        'duration': delay,
        'timestamp': datetime.utcnow().isoformat()
    }


# Sidebar
st.sidebar.title("🔧 Pipeline Controls")

st.sidebar.markdown("---")

# Pipeline controls
st.sidebar.subheader("⚙️ Configuration")
pipeline_source = st.sidebar.selectbox(
    "Data Source",
    ["Upwork Jobs API", "LinkedIn Jobs", "Custom REST API", "Database CDC"]
)

schedule = st.sidebar.selectbox(
    "Schedule",
    ["Hourly", "Every 6 Hours", "Daily", "On-Demand"]
)

incremental_mode = st.sidebar.checkbox("Incremental Mode", value=True)
enable_cdc = st.sidebar.checkbox("Enable CDC", value=False)

st.sidebar.markdown("---")

# Run pipeline button
run_pipeline = st.sidebar.button("🚀 Run Pipeline Now", type="primary")

st.sidebar.markdown("---")

# Quick stats
st.sidebar.subheader("📊 Quick Stats")
st.sidebar.metric("Total Runs", len(st.session_state.pipeline_run['runs']))
st.sidebar.metric("Success Rate", f"{st.session_state.pipeline_run['metrics']['success_rate']:.1f}%")


# Main content
st.markdown('<p class="main-header">🔄 Incremental ETL Pipeline</p>', unsafe_allow_html=True)

# Architecture section
st.header("🏗️ Architecture")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="step-card step-inggest">
        <h3>📥 Ingest</h3>
        <p>Poll APIs with watermark tracking</p>
        <ul>
            <li>Incremental fetch</li>
            <li>API authentication</li>
            <li>Raw S3 storage</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="step-card step-transform">
        <h3>🔄 Transform</h3>
        <p>Clean, validate, enrich</p>
        <ul>
            <li>Schema normalization</li>
            <li>Data validation</li>
            <li>PII handling</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="step-card step-load">
        <h3>📤 Load</h3>
        <p>Multi-format output</p>
        <ul>
            <li>JSON / Parquet</li>
            <li>Snowflake ready</li>
            <li>Analytics output</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="step-card" style="border-left: 4px solid #17a2b8;">
        <h3>💾 State</h3>
        <p>Watermark tracking</p>
        <ul>
            <li>DynamoDB state</li>
            <li>Idempotent runs</li>
            <li>Fault tolerance</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Interactive demo section
st.header("🎯 Live Pipeline Demo")

if run_pipeline:
    st.info(f"🚀 Starting pipeline run for: {pipeline_source}")
    
    # Generate demo data
    with st.spinner("Generating demo data..."):
        records = generate_demo_data()
    
    # Ingest stage
    st.subheader("📥 Stage 1: Ingestion")
    with st.expander("View Ingest Details", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Source:** {pipeline_source}")
            st.write(f"**Mode:** {'Incremental' if incremental_mode else 'Full Load'}")
            st.write(f"**Records fetched:** {len(records)}")
        with col2:
            # Simulate API call
            run_pipeline_stage("Ingestion", records, delay=1.5)
            st.success(f"✅ Successfully ingested {len(records)} records")
    
    # Transform stage
    st.subheader("🔄 Stage 2: Transformation")
    with st.expander("View Transform Details", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            # Simulate transformation
            cleaned_records = []
            for r in records:
                r['title'] = r['title'].strip().title()
                r['company'] = r['company'].strip()
                cleaned_records.append(r)
            
            run_pipeline_stage("Transformation", cleaned_records, delay=1)
            st.success(f"✅ Transformed {len(cleaned_records)} records")
        with col2:
            st.write("**Transformations applied:**")
            st.write("- Title case normalization")
            st.write("- Whitespace trimming")
            st.write("- Skill extraction")
    
    # Load stage
    st.subheader("📤 Stage 3: Load")
    with st.expander("View Load Details", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            run_pipeline_stage("Load (JSON)", cleaned_records, delay=0.5)
            st.success("✅ JSON output")
        with col2:
            run_pipeline_stage("Load (Parquet)", cleaned_records, delay=0.5)
            st.success("✅ Parquet output")
        with col3:
            run_pipeline_stage("Load (Snowflake)", cleaned_records, delay=0.5)
            st.success("✅ Snowflake format")
    
    # Final metrics
    st.subheader("📊 Run Metrics")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Records Processed", len(cleaned_records))
    m2.metric("Duration", "3.5s")
    m3.metric("Success Rate", "100%")
    m4.metric("Output Formats", "3")
    
    # Store in session
    run_result = {
        'run_id': str(uuid.uuid4())[:8],
        'source': pipeline_source,
        'records': len(cleaned_records),
        'timestamp': datetime.utcnow().isoformat(),
        'success': True
    }
    st.session_state.pipeline_run['runs'].append(run_result)
    st.session_state.pipeline_run['metrics']['total_records'] += len(cleaned_records)
    st.session_state.pipeline_run['metrics']['success_rate'] = 100.0
    st.session_state.pipeline_run['metrics']['last_run'] = datetime.utcnow().isoformat()
    
    st.success("🎉 Pipeline run completed successfully!")

# Show sample data
st.header("📋 Sample Data Preview")

if st.checkbox("Show sample input data"):
    sample_data = generate_demo_data()
    df = pd.DataFrame(sample_data[:10])
    st.dataframe(df, use_container_width=True)

if st.checkbox("Show sample output data"):
    # Simulate transformed output
    output_data = []
    for r in generate_demo_data()[:10]:
        output_data.append({
            'record_id': r['id'],
            'source': r['source'],
            'job_title': r['title'].strip().title(),
            'normalized_location': r['location'],
            'skills_array': r['skills'].split(', '),
            'payload_hash': str(hash(r['title']))[:16],
            'processed_timestamp': datetime.utcnow().isoformat(),
            'data_quality': 'passed'
        })
    
    df_output = pd.DataFrame(output_data)
    st.dataframe(df_output, use_container_width=True)

# Technical details
st.header("🔧 Technical Details")

with st.expander("View Lambda Function Code"):
    st.code("""
def handler(event, context):
    # Get watermark from DynamoDB
    watermark = get_watermark(pipeline_id, source)
    
    # Fetch incremental data
    records = fetch_from_api(api_url, watermark)
    
    # Save raw data to S3
    s3_client.put_object(Bucket=RAW_BUCKET, Key=key, Body=json.dumps(records))
    
    # Update watermark
    save_watermark(pipeline_id, source, new_watermark)
    
    return {"statusCode": 200, "records": len(records)}
    """, language="python")

with st.expander("View Infrastructure as Code"):
    st.code("""
# AWS CDK Stack Definition
raw_bucket = s3.Bucket(self, "RawDataBucket", ...)
processed_bucket = s3.Bucket(self, "ProcessedBucket", ...)

watermark_table = dynamodb.Table(
    self, "WatermarkTable",
    partition_key={"name": "pipeline_id", "type": "STRING"},
    sort_key={"name": "source_name", "type": "STRING"}
)

ingest_lambda = _lambda.Function(
    self, "IngestLambda",
    runtime=_lambda.Runtime.PYTHON_3_11,
    handler="ingest.handler",
    code=_lambda.Code.from_asset("lambda/ingest")
)
    """, language="python")

# Use cases
st.header("💼 Use Cases This Demonstrates")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### Perfect For:
    - ✅ API → Data Warehouse pipelines
    - ✅ Incremental data syncs
    - ✅ Real-time job aggregators
    - ✅ Multi-source data consolidation
    - ✅ ETL modernization projects
    """)

with col2:
    st.markdown("""
    ### Client Benefits:
    - 💰 Cost-effective (Lambda, pay-per-use)
    - ⚡ Fast (serverless, auto-scale)
    - 🔒 Reliable (watermark, idempotent)
    - 📊 Monitored (CloudWatch)
    - 🚀 Easy to extend
    """)

# Pricing estimate
st.header("💰 Cost Estimate")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("S3 Storage", "~$0.023/GB/mo")

with col2:
    st.metric("Lambda (1M runs)", "Free tier")

with col3:
    st.metric("DynamoDB", "~$0.25/GB/mo")

st.info("💡 This demo runs entirely on AWS free tier for typical small workloads!")

# Footer
st.markdown("---")
st.markdown("*Built with AWS CDK, Lambda, and Streamlit*")
