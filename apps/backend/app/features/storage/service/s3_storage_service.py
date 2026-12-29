from collections.abc import Iterator

from fastapi import UploadFile

from app.features.storage.s3.client import S3ClientDep
from app.features.storage.service.storage_service_base import StorageServiceBase


class S3StorageService(StorageServiceBase):
    def __init__(self, s3Client: S3ClientDep, bucketName: str):
        self.s3Client = s3Client
        self.bucketName = bucketName

    def upload_file(self, file: UploadFile, file_key: str) -> None:
        file.file.seek(0)
        extra_args = {"ContentType": file.content_type} if file.content_type else {}
        self.s3Client.upload_fileobj(
            file.file,
            self.bucketName,
            file_key,
            ExtraArgs=extra_args,
        )

    def delete_file(self, file_key: str) -> None:
        self.s3Client.delete_object(Bucket=self.bucketName, Key=file_key)

    def download_file(self, file_key: str) -> Iterator[bytes]:
        stored_object = self.s3Client.get_object(Bucket=self.bucketName, Key=file_key)
        return stored_object["Body"].iter_chunks()
