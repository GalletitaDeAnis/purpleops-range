from __future__ import annotations

import boto3
from botocore.client import Config
from app.core.config import settings

def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )

def put_object(key: str, data: bytes, content_type: str = "application/octet-stream") -> None:
    client = s3_client()
    client.put_object(Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=content_type)

def get_object_bytes(key: str) -> bytes:
    client = s3_client()
    obj = client.get_object(Bucket=settings.s3_bucket, Key=key)
    return obj["Body"].read()
