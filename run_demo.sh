#!/bin/bash
# Run the Streamlit demo app

cd "$(dirname "$0")"

echo "🚀 Starting Incremental ETL Pipeline Demo..."
echo ""
echo "Installing dependencies..."
pip install -r streamlit_app/requirements.txt -q

echo ""
echo "Starting Streamlit on http://localhost:8501"
streamlit run streamlit_app/app.py --server.port 8501
