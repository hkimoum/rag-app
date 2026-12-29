from io import BytesIO

from botocore.response import StreamingBody
from fastapi import UploadFile

from app.features.storage.service.s3_storage_service import S3StorageService


class FakeS3Client:
    def __init__(self):
        self.upload_args = None
        self.delete_args = None

    def upload_fileobj(self, file, bucket: str, file_key: str, ExtraArgs: dict):
        self.upload_args = (file.read(), bucket, file_key, ExtraArgs)

    def delete_object(self, **kwargs):
        self.delete_args = kwargs

    def get_object(self, **kwargs):
        self.get_args = kwargs
        return {"Body": StreamingBody(BytesIO(b"payload"), len(b"payload"))}


def test_s3_storage_uses_internal_key_and_upload_metadata():
    client = FakeS3Client()
    storage_service = S3StorageService(client, "private-bucket")
    upload = UploadFile(
        file=BytesIO(b"payload"),
        filename="customer-name.txt",
        headers={"content-type": "text/plain"},
    )

    storage_service.upload_file(upload, "attachments/generated-id")
    storage_service.delete_file("attachments/generated-id")

    assert client.upload_args == (
        b"payload",
        "private-bucket",
        "attachments/generated-id",
        {"ContentType": "text/plain"},
    )
    assert client.delete_args == {
        "Bucket": "private-bucket",
        "Key": "attachments/generated-id",
    }


def test_s3_storage_downloads_object_content():
    client = FakeS3Client()
    storage_service = S3StorageService(client, "private-bucket")

    content = b"".join(storage_service.download_file("attachments/generated-id"))

    assert content == b"payload"
    assert client.get_args == {
        "Bucket": "private-bucket",
        "Key": "attachments/generated-id",
    }
