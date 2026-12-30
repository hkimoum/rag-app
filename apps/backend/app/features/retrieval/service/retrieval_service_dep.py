from typing import Annotated

from fastapi import Depends

from app.features.retrieval.service.retrieval_service import RetrievalService
from app.features.retrieval.service.retrieval_service_base import RetrievalServiceBase


def get_retrieval_service() -> RetrievalServiceBase:
    return RetrievalService()


RetrievalServiceDep = Annotated[RetrievalServiceBase, Depends(get_retrieval_service)]
