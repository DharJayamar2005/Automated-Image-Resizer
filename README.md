# Automated Image Resizer

Serverless image processing pipeline on AWS. Uploading an image to an S3 bucket
triggers a Lambda function that generates thumbnails in multiple sizes and stores
them in a separate bucket.

## Architecture
(Add diagram here)

## Services
- **S3** – source and thumbnail storage, event notifications
- **Lambda** (Python 3.12, Pillow) – image processing
- **IAM** – least-privilege execution role
- **CloudWatch Logs** – monitoring and debugging

## Setup
1. `./build.sh`
2. `cd infra && terraform init && terraform apply`
3. Upload an image to the source bucket and check the destination bucket

## Test Results
- Images processed: [X]
- Average duration: [Y] ms

## Cost and Teardown
Resources were deleted with `terraform destroy` after testing.
