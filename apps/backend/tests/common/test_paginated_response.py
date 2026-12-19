import pytest

from common.schema.paginated_response import PaginatedResponse


@pytest.mark.parametrize(
    ("total", "size", "pages"),
    [(0, 50, 0), (1, 50, 1), (50, 50, 1), (51, 50, 2), (101, 50, 3)],
)
def test_pages_rounds_up(total, size, pages):
    response = PaginatedResponse[int](items=[], total=total, page=1, size=size)

    assert response.pages == pages
    assert response.model_dump()["pages"] == pages
