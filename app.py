"""
AWS CDK Application Entry Point

Deploy the Incremental ETL Pipeline with:
    cdk deploy
"""

import aws_cdk as cdk
from incremental_etl_stack import IncrementalEtlStack


app = cdk.App()

# Environment - specify account and region
env = cdk.Environment(
    account="123456789012",  # Replace with your AWS account
    region="us-east-1"       # Replace with your desired region
)

stack = IncrementalEtlStack(
    app, 
    "IncrementalEtlStack",
    env=env,
    description="Incremental ETL Pipeline with AWS CDK"
)

# Add tags
cdk.Tags.of(stack).add("Project", "IncrementalETL")
cdk.Tags.of(stack).add("Environment", "Demo")

app.synth()
