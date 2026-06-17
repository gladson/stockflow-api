"""Get stock movement history with pagination."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.stock_dto import StockMovementOutputDTO
from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
from inventory.domain.ports.repositories import StockMovementRepository


class GetMovementHistoryUseCase(AbstractUseCase[dict, PaginatedOutput[StockMovementOutputDTO]]):
    """Retrieves movement history with pagination."""

    def __init__(self, movement_repo: StockMovementRepository):
        self.movement_repo = movement_repo

    def execute(self, input_dto: dict) -> PaginatedOutput[StockMovementOutputDTO]:
        try:
            product_id = input_dto["product_id"]
            page = input_dto.get("page", 1)
            limit = input_dto.get("limit", 20)
            params = PaginationParams(page=page, limit=limit)

            total = self.movement_repo.count_by_product(product_id)
            movements = self.movement_repo.list_by_product(
                product_id=product_id, skip=params.offset, limit=params.limit,
            )

            docs = [
                StockMovementOutputDTO(
                    id=m.id, product_id=m.product_id,
                    movement_type=m.movement_type.value,
                    quantity=m.quantity, unit_price=m.unit_price,
                    reason=m.reason, supplier_id=m.supplier_id,
                    user_id=m.user_id, created_at=m.created_at,
                )
                for m in movements
            ]
            return PaginatedOutput.from_results(docs=docs, total=total, params=params)
        except Exception as e:
            output = PaginatedOutput[StockMovementOutputDTO]()
            output.add_error(str(e))
            return output
