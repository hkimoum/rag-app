from collections.abc import Iterator

from fastapi import UploadFile

from app.features.storage.s3.client import S3Client
from app.features.storage.service.storage_service_base import StorageServiceBase


class S3StorageService(StorageServiceBase):
    def __init__(self, s3_client: S3Client, bucket_name: str):
        self.s3_client = s3_client
        self.bucket_name = bucket_name

    def upload_file(self, file: UploadFile, file_key: str) -> None:
        file.file.seek(0)
        extra_args = {"ContentType": file.content_type} if file.content_type else {}
        self.s3_client.upload_fileobj(
            file.file,
            self.bucket_name,
            file_key,
            ExtraArgs=extra_args,
        )

    def delete_file(self, file_key: str) -> None:
        self.s3_client.delete_object(Bucket=self.bucket_name, Key=file_key)

    def download_file(self, file_key: str) -> Iterator[bytes]:
        stored_object = self.s3_client.get_object(Bucket=self.bucket_name, Key=file_key)
        return stored_object["Body"].iter_chunks()
