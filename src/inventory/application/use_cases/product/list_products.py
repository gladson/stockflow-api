"""List products with filters and pagination."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.product_dto import ProductOutputDTO
from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
from inventory.domain.ports.repositories import ProductRepository


class ListProductsUseCase(AbstractUseCase[dict, PaginatedOutput[ProductOutputDTO]]):
    """Lists products with optional filters and pagination."""

    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    def execute(self, input_dto: dict) -> PaginatedOutput[ProductOutputDTO]:
        try:
            active_only = input_dto.get("active_only", True)
            category_id = input_dto.get("category_id")
            search = input_dto.get("search")
            page = input_dto.get("page", 1)
            limit = input_dto.get("limit", 20)
            params = PaginationParams(page=page, limit=limit)

            total = self.product_repo.count_all(
                active_only=active_only, category_id=category_id, search=search
            )
            products = self.product_repo.list_all(
                active_only=active_only, category_id=category_id, search=search,
                skip=params.offset, limit=params.limit,
            )

            docs = [
                ProductOutputDTO(
                    id=p.id, sku=str(p.sku), name=p.name, description=p.description,
                    category_id=p.category_id, unit_of_measure=p.unit_of_measure.value,
                    cost_price=p.cost_price.amount, selling_price=p.selling_price.amount,
                    is_active=p.is_active, created_at=p.created_at, updated_at=p.updated_at,
                )
                for p in products
            ]
            return PaginatedOutput.from_results(docs=docs, total=total, params=params)
        except Exception as e:
            output = PaginatedOutput[ProductOutputDTO]()
            output.add_error(str(e))
            return output
