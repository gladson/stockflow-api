"""List low stock items with pagination."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.stock_dto import StockItemOutputDTO
from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
from inventory.domain.ports.repositories import StockRepository, ProductRepository


class ListLowStockUseCase(AbstractUseCase[dict, PaginatedOutput[StockItemOutputDTO]]):
    """Lists products below minimum stock threshold."""

    def __init__(self, stock_repo: StockRepository, product_repo: ProductRepository):
        self.stock_repo = stock_repo
        self.product_repo = product_repo

    def execute(self, input_dto: dict | None = None) -> PaginatedOutput[StockItemOutputDTO]:
        try:
            data = input_dto or {}
            page = data.get("page", 1)
            limit = data.get("limit", 20)
            params = PaginationParams(page=page, limit=limit)

            all_low = self.stock_repo.list_low_stock()
            total = len(all_low)
            # manual slice for pagination since low_stock has no DB-level pagination
            paged = all_low[params.offset : params.offset + params.limit]

            docs = []
            for item in paged:
                product = self.product_repo.get_by_id(item.product_id)
                docs.append(StockItemOutputDTO(
                    id=item.id, product_id=item.product_id,
                    product_name=product.name if product else "",
                    product_sku=str(product.sku) if product else "",
                    quantity=item.quantity,
                    min_stock=item.threshold.min_stock,
                    ideal_stock=item.threshold.ideal_stock,
                    location=item.location,
                ))
            return PaginatedOutput.from_results(docs=docs, total=total, params=params)
        except Exception as e:
            output = PaginatedOutput[StockItemOutputDTO]()
            output.add_error(str(e))
            return output
