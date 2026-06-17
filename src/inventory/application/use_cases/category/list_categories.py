"""List categories with pagination."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.category_dto import CategoryOutputDTO
from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
from inventory.domain.ports.repositories import CategoryRepository


class ListCategoriesUseCase(AbstractUseCase[dict, PaginatedOutput[CategoryOutputDTO]]):
    """Lists categories with pagination."""

    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    def execute(self, input_dto: dict | None = None) -> PaginatedOutput[CategoryOutputDTO]:
        try:
            data = input_dto or {}
            page = data.get("page", 1)
            limit = data.get("limit", 20)
            active_only = data.get("active_only", True)
            params = PaginationParams(page=page, limit=limit)

            total = self.category_repo.count_all(active_only=active_only)
            categories = self.category_repo.list_all(active_only=active_only)
            # Manual pagination for simplicity
            paged = categories[params.offset : params.offset + params.limit]

            docs = [
                CategoryOutputDTO(
                    id=c.id, name=c.name, description=c.description,
                    parent_id=c.parent_id, is_active=c.is_active,
                )
                for c in paged
            ]
            return PaginatedOutput.from_results(docs=docs, total=total, params=params)
        except Exception as e:
            output = PaginatedOutput[CategoryOutputDTO]()
            output.add_error(str(e))
            return output
