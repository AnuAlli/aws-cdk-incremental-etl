"""
Incremental ETL Pipeline Infrastructure
AWS CDK Stack for a data engineering demo project
"""

from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_dynamodb as dynamodb,
    aws_events as events,
    aws_events_targets as targets,
    Duration,
    RemovalPolicy,
    CfnOutput,
)
from constructs import Construct
import aws_cdk as cdk


class IncrementalEtlStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ============================================
        # S3 BUCKETS
        # ============================================
        
        # Raw data bucket - stores incoming data
        self.raw_bucket = s3.Bucket(
            self, "RawDataBucket",
            bucket_name=f"incremental-etl-raw-{self.account}",
            removal_policy=RemovalPolicy.RETAIN,
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
        )
        
        # Processed data bucket - stores transformed data
        self.processed_bucket = s3.Bucket(
            self, "ProcessedDataBucket",
            bucket_name=f"incremental-etl-processed-{self.account}",
            removal_policy=RemovalPolicy.RETAIN,
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
        )
        
        # Glue scripts bucket
        self.scripts_bucket = s3.Bucket(
            self, "ScriptsBucket",
            bucket_name=f"incremental-etl-scripts-{self.account}",
            removal_policy=RemovalPolicy.DESTROY,
        )

        # ============================================
        # DYNAMODB - Watermark State Table
        # ============================================
        
        self.watermark_table = dynamodb.Table(
            self, "WatermarkTable",
            table_name="incremental_etl_watermarks",
            partition_key=dynamodb.Attribute(
                name="pipeline_id",
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="source_name",
                type=dynamodb.AttributeType.STRING
            ),
            removal_policy=RemovalPolicy.RETAIN,
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
        )

        # ============================================
        # IAM ROLES
        # ============================================
        
        # Lambda execution role
        self.lambda_role = iam.Role(
            self, "LambdaExecutionRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                ),
            ]
        )
        
        # Add S3 permissions
        self.lambda_role.add_to_policy(iam.PolicyStatement(
            actions=[
                "s3:GetObject",
                "s3:PutObject",
                "s3:ListBucket",
            ],
            resources=[
                self.raw_bucket.bucket_arn,
                self.raw_bucket.bucket_arn + "/*",
                self.processed_bucket.bucket_arn,
                self.processed_bucket.bucket_arn + "/*",
            ]
        ))
        
        # Add DynamoDB permissions
        self.lambda_role.add_to_policy(iam.PolicyStatement(
            actions=[
                "dynamodb:GetItem",
                "dynamodb:PutItem",
                "dynamodb:UpdateItem",
                "dynamodb:Query",
            ],
            resources=[self.watermark_table.table_arn]
        ))

        # ============================================
        # LAMBDA FUNCTIONS
        # ============================================
        
        # Ingestion Lambda
        self.ingest_lambda = _lambda.Function(
            self, "IngestLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="ingest.handler",
            code=_lambda.Code.from_asset("lambda/ingest"),
            role=self.lambda_role,
            environment={
                "RAW_BUCKET": self.raw_bucket.bucket_name,
                "WATERMARK_TABLE": self.watermark_table.table_name,
            },
            timeout=Duration.minutes(5),
            memory_size=512,
        )
        
        # Transform Lambda
        self.transform_lambda = _lambda.Function(
            self, "TransformLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="transform.handler",
            code=_lambda.Code.from_asset("lambda/transform"),
            role=self.lambda_role,
            environment={
                "RAW_BUCKET": self.raw_bucket.bucket_name,
                "PROCESSED_BUCKET": self.processed_bucket.bucket_name,
            },
            timeout=Duration.minutes(5),
            memory_size=1024,
        )
        
        # Load Lambda
        self.load_lambda = _lambda.Function(
            self, "LoadLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="load.handler",
            code=_lambda.Code.from_asset("lambda/load"),
            role=self.lambda_role,
            environment={
                "PROCESSED_BUCKET": self.processed_bucket.bucket_name,
            },
            timeout=Duration.minutes(5),
            memory_size=512,
        )

        # ============================================
        # CLOUDWATCH EVENT SCHEDULE
        # ============================================
        
        # Run ETL every hour
        self.etl_schedule = events.Rule(
            self, "EtlScheduleRule",
            schedule=events.Schedule.rate(Duration.hours(1)),
            targets=[
                targets.LambdaFunction(self.ingest_lambda)
            ]
        )

        # ============================================
        # OUTPUTS
        # ============================================
        
        CfnOutput(
            self, "RawDataBucket",
            value=self.raw_bucket.bucket_name,
            description="S3 bucket for raw incoming data"
        )
        
        CfnOutput(
            self, "ProcessedDataBucket", 
            value=self.processed_bucket.bucket_name,
            description="S3 bucket for processed data"
        )
        
        CfnOutput(
            self, "WatermarkTable",
            value=self.watermark_table.table_name,
            description="DynamoDB table for watermark state"
        )
