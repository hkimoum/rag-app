from math import ceil

from pydantic import BaseModel, computed_field


class PaginatedResponse[T](BaseModel):
    items: list[T]
    total: int
    page: int
    size: int

    @computed_field
    @property
    def pages(self) -> int:
        return ceil(self.total / self.size)
