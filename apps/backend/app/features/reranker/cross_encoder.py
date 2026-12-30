from functools import lru_cache

from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder


@lru_cache
def get_cross_encoder_reranker() -> CrossEncoderReranker:
    model = HuggingFaceCrossEncoder(model_name="BAAI/bge-reranker-v2-m3")
    return CrossEncoderReranker(model=model, top_n=3)
