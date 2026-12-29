import io
import os
import urllib.parse

import boto3
from PIL import Image

s3 = boto3.client("s3")

DEST_BUCKET = os.environ["DEST_BUCKET"]
THUMBNAIL_SIZES = [(128, 128), (256, 256)]
SUPPORTED_FORMATS = {"JPEG", "PNG", "GIF", "WEBP"}


def handler(event, context):
    results = []

    for record in event["Records"]:
        source_bucket = record["s3"]["bucket"]["name"]
        # S3 URL-encodes object keys in event payloads
        source_key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

        try:
            results.append(process_image(source_bucket, source_key))
        except Exception as exc:
            # Log and continue so one bad file doesn't fail the whole batch
            print(f"Failed to process {source_key}: {exc}")
            results.append({"key": source_key, "status": "failed"})

    return {"processed": results}


def process_image(source_bucket, source_key):
    response = s3.get_object(Bucket=source_bucket, Key=source_key)
    image_bytes = response["Body"].read()

    with Image.open(io.BytesIO(image_bytes)) as original:
        image_format = original.format
        if image_format not in SUPPORTED_FORMATS:
            print(f"Skipping unsupported format {image_format}: {source_key}")
            return {"key": source_key, "status": "skipped"}

        base_name = source_key.rsplit(".", 1)[0]
        extension = image_format.lower()
        if extension == "jpeg":
            extension = "jpg"

        written = []
        for width, height in THUMBNAIL_SIZES:
            thumb = original.copy()
            thumb.thumbnail((width, height))  # keeps aspect ratio

            # JPEG can't store transparency, so convert RGBA/P images first
            if image_format == "JPEG" and thumb.mode != "RGB":
                thumb = thumb.convert("RGB")

            buffer = io.BytesIO()
            thumb.save(buffer, format=image_format)
            buffer.seek(0)

            dest_key = f"thumbnails/{width}x{height}/{base_name}.{extension}"
            s3.put_object(
                Bucket=DEST_BUCKET,
                Key=dest_key,
                Body=buffer,
                ContentType=f"image/{extension}",
            )
            written.append(dest_key)

    return {"key": source_key, "status": "processed", "outputs": written}