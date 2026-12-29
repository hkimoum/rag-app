from typing import TYPE_CHECKING, Annotated, cast

import boto3
from fastapi import Depends

from core.config import settings

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client
else:
    # The type stubs are a dev dependency, so production has no such module.
    S3Client = object

client = cast(
    S3Client,
    boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY.get_secret_value(),
        region_name=settings.S3_REGION,
    ),
)


def get_s3_client() -> S3Client:
    return client


S3ClientDep = Annotated[S3Client, Depends(get_s3_client)]
