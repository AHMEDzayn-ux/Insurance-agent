"""Idempotent local-only S3 bucket bootstrap; IAM is handled by the RustFS CLI."""

import os

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError


def main() -> None:
    endpoint = os.environ["CLAIMS_STORAGE_BOOTSTRAP_ENDPOINT"]
    access_key = os.environ["RUSTFS_ROOT_ACCESS_KEY"]
    secret_key = os.environ["RUSTFS_ROOT_SECRET_KEY"]
    bucket = os.environ.get("CLAIMS_STORAGE_BUCKET", "claims-quarantine")
    allowed_origin = os.environ.get("CLAIMS_STORAGE_CORS_ORIGIN", "http://127.0.0.1:5173")
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name="us-east-1",
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
    try:
        client.create_bucket(Bucket=bucket)
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") not in {
            "BucketAlreadyExists",
            "BucketAlreadyOwnedByYou",
        }:
            raise
    client.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})
    client.put_bucket_cors(
        Bucket=bucket,
        CORSConfiguration={
            "CORSRules": [
                {
                    "AllowedMethods": ["PUT"],
                    "AllowedOrigins": [allowed_origin],
                    "AllowedHeaders": [
                        "content-type",
                        "x-amz-checksum-sha256",
                        "x-amz-meta-expected-sha256",
                        "x-amz-meta-expected-size",
                    ],
                    "ExposeHeaders": ["etag", "x-amz-version-id"],
                    "MaxAgeSeconds": 300,
                }
            ]
        },
    )
    client.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": True,
            "IgnorePublicAcls": True,
            "BlockPublicPolicy": True,
            "RestrictPublicBuckets": True,
        },
    )


if __name__ == "__main__":
    main()
