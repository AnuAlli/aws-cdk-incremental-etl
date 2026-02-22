# Streamlit Demo App

Interactive demo app to showcase the Incremental ETL Pipeline to clients.

## Quick Start

```bash
# Run the demo
cd aws-cdk-incremental-etl
./run_demo.sh
```

Or manually:

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

## What It Shows

### 1. Architecture Overview
- Visual diagram of the pipeline stages
- Component breakdown (Ingest → Transform → Load)
- State management with DynamoDB

### 2. Live Pipeline Demo
- Interactive "Run Pipeline" button
- Real-time progress through each stage
- Generated demo data
- Metrics after completion

### 3. Data Preview
- Sample input data (jobs from APIs)
- Sample output data (transformed, normalized)
- Showcasing data quality improvements

### 4. Technical Details
- Lambda function code snippets
- CDK infrastructure as code
- Explanation of patterns used

### 5. Use Cases & Pricing
- Perfect use cases for this architecture
- Client benefits
- Cost estimates (shows it's free-tier friendly)

## Customization

### Change Demo Data
Edit the `generate_demo_data()` function in `app.py` to use your actual data sources.

### Add Your Branding
```python
st.set_page_config(
    page_title="Your Company - ETL Pipeline",
    page_icon="🏢",
)
```

### Add More Metrics
```python
st.metric("Your Metric", value)
```

## Deployment

### Local (For Demos)
```bash
streamlit run app.py
```

### Cloud (For Remote Clients)
```bash
# Deploy to Streamlit Community Cloud
pip install streamlit
streamlit deploy app.py

# Or use Streamlit in Snowflake
```

### As Docker
```dockerfile
FROM python:3.11
RUN pip install streamlit pandas
COPY app.py .
CMD ["streamlit", "run", "app.py", "--server.port", "8501"]
```

## Use in Upwork Proposals

1. **Record a Loom video** of you clicking through the demo
2. **Share the repo** with the client
3. **Live demo** during sales calls
4. **Customize** for their specific use case

## Screenshots

The demo includes:
- Clean header with AWS orange branding
- 4-column architecture cards
- Expandable pipeline stages
- Real-time progress bars
- Metrics dashboard
- Code snippets
- Pricing estimates
